/*
 * Worlds of Ultima Traditional Chinese High-Res Localization
 * Pure C++17 Common Core (wou_zh_core.cpp)
 *
 * SPDX-License-Identifier: GPL-2.0-or-later
 */

#include "wou_zh_core.h"

#include <algorithm>
#include <cctype>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <sstream>

namespace wou_zh {

/* ============================================================================
 * 1. Standalone RFC 6234 SHA-256
 * ============================================================================ */

namespace {

constexpr uint32_t kSha256K[64] = {
    0x428a2f98u, 0x71374491u, 0xb5c0fbcfu, 0xe9b5dba5u,
    0x3956c25bu, 0x59f111f1u, 0x923f82a4u, 0xab1c5ed5u,
    0xd807aa98u, 0x12835b01u, 0x243185beu, 0x550c7dc3u,
    0x72be5d74u, 0x80deb1feu, 0x9bdc06a7u, 0xc19bf174u,
    0xe49b69c1u, 0xefbe4786u, 0x0fc19dc6u, 0x240ca1ccu,
    0x2de92c6fu, 0x4a7484aau, 0x5cb0a9dcu, 0x76f988dau,
    0x983e5152u, 0xa831c66du, 0xb00327c8u, 0xbf597fc7u,
    0xc6e00bf3u, 0xd5a79147u, 0x06ca6351u, 0x14292967u,
    0x27b70a85u, 0x2e1b2138u, 0x4d2c6dfcu, 0x53380d13u,
    0x650a7354u, 0x766a0abbu, 0x81c2c92eu, 0x92722c85u,
    0xa2bfe8a1u, 0xa81a664bu, 0xc24b8b70u, 0xc76c51a3u,
    0xd192e819u, 0xd6990624u, 0xf40e3585u, 0x106aa070u,
    0x19a4c116u, 0x1e376c08u, 0x2748774cu, 0x34b0bcb5u,
    0x391c0cb3u, 0x4ed8aa4au, 0x5b9cca4fu, 0x682e6ff3u,
    0x748f82eeu, 0x78a5636fu, 0x84c87814u, 0x8cc70208u,
    0x90befffau, 0xa4506cebu, 0xbef9a3f7u, 0xc67178f2u
};

inline uint32_t Rotr32(uint32_t x, uint32_t n) {
    return (x >> n) | (x << (32u - n));
}

struct Sha256Ctx {
    uint32_t h[8] = {
        0x6a09e667u, 0xbb67ae85u, 0x3c6ef372u, 0xa54ff53au,
        0x510e527fu, 0x9b05688cu, 0x1f83d9abu, 0x5be0cd19u
    };
    uint8_t buf[64] = {0};
    size_t buflen = 0;
    uint64_t total_bytes = 0;

    void Transform(const uint8_t block[64]) {
        uint32_t w[64];
        for (int i = 0; i < 16; ++i) {
            w[i] = (uint32_t(block[i * 4]) << 24) |
                   (uint32_t(block[i * 4 + 1]) << 16) |
                   (uint32_t(block[i * 4 + 2]) << 8) |
                   uint32_t(block[i * 4 + 3]);
        }
        for (int i = 16; i < 64; ++i) {
            uint32_t s0 = Rotr32(w[i - 15], 7) ^ Rotr32(w[i - 15], 18) ^ (w[i - 15] >> 3);
            uint32_t s1 = Rotr32(w[i - 2], 17) ^ Rotr32(w[i - 2], 19) ^ (w[i - 2] >> 10);
            w[i] = w[i - 16] + s0 + w[i - 7] + s1;
        }
        uint32_t a = h[0], b = h[1], c = h[2], d = h[3];
        uint32_t e = h[4], f = h[5], g = h[6], hh = h[7];
        for (int i = 0; i < 64; ++i) {
            uint32_t S1 = Rotr32(e, 6) ^ Rotr32(e, 11) ^ Rotr32(e, 25);
            uint32_t ch = (e & f) ^ ((~e) & g);
            uint32_t t1 = hh + S1 + ch + kSha256K[i] + w[i];
            uint32_t S0 = Rotr32(a, 2) ^ Rotr32(a, 13) ^ Rotr32(a, 22);
            uint32_t maj = (a & b) ^ (a & c) ^ (b & c);
            uint32_t t2 = S0 + maj;
            hh = g; g = f; f = e; e = d + t1;
            d = c; c = b; b = a; a = t1 + t2;
        }
        h[0] += a; h[1] += b; h[2] += c; h[3] += d;
        h[4] += e; h[5] += f; h[6] += g; h[7] += hh;
    }

    void Update(const uint8_t *data, size_t len) {
        total_bytes += len;
        size_t i = 0;
        if (buflen > 0) {
            while (i < len && buflen < 64) buf[buflen++] = data[i++];
            if (buflen == 64) {
                Transform(buf);
                buflen = 0;
            }
        }
        while (i + 64 <= len) {
            Transform(data + i);
            i += 64;
        }
        while (i < len) buf[buflen++] = data[i++];
    }

    std::string FinalHex() {
        uint64_t bit_len = total_bytes * 8ull;
        uint8_t pad = 0x80;
        Update(&pad, 1);
        uint8_t zero = 0x00;
        while (buflen != 56) Update(&zero, 1);
        uint8_t len_bytes[8];
        for (int i = 7; i >= 0; --i) {
            len_bytes[i] = uint8_t(bit_len & 0xFFu);
            bit_len >>= 8;
        }
        Update(len_bytes, 8);
        char out[65];
        for (int i = 0; i < 8; ++i) {
            std::snprintf(out + i * 8, 9, "%08x", h[i]);
        }
        out[64] = '\0';
        return std::string(out);
    }
};

std::string ToLowerAscii(const std::string &s) {
    std::string out = s;
    for (char &c : out) {
        if (c >= 'A' && c <= 'Z') c = char(c - 'A' + 'a');
    }
    return out;
}

std::string UnescapePackField(const std::string &s) {
    std::string out;
    out.reserve(s.size());
    for (size_t i = 0; i < s.size(); ++i) {
        if (s[i] == '\\' && i + 1 < s.size()) {
            char nx = s[i + 1];
            if (nx == 'n') { out.push_back('\n'); ++i; continue; }
            if (nx == 't') { out.push_back('\t'); ++i; continue; }
            if (nx == 'r') { out.push_back('\r'); ++i; continue; }
            if (nx == '\\') { out.push_back('\\'); ++i; continue; }
        }
        out.push_back(s[i]);
    }
    return out;
}

bool IsLineStartForbiddenCjkPunct(uint32_t cp) {
    switch (cp) {
        case 0x3001: /* 、 */
        case 0x3002: /* 。 */
        case 0xFF0C: /* ， */
        case 0xFF0E: /* ． */
        case 0xFF01: /* ！ */
        case 0xFF1F: /* ？ */
        case 0xFF1A: /* ： */
        case 0xFF1B: /* ； */
        case 0x300D: /* 」 */
        case 0x300F: /* 』 */
        case 0xFF09: /* ） */
        case 0x300B: /* 》 */
        case 0x3009: /* 〉 */
        case 0x201D: /* ” */
        case 0x2019: /* ’ */
        case ')':
        case '.':
        case ',':
        case '!':
        case '?':
        case ':':
        case ';':
            return true;
        default:
            return false;
    }
}

bool IsAsciiWordChar(uint32_t cp) {
    return (cp >= '0' && cp <= '9') ||
           (cp >= 'A' && cp <= 'Z') ||
           (cp >= 'a' && cp <= 'z') ||
           cp == '_' || cp == '\'' || cp == '-';
}

} /* namespace */

std::string Sha256Hex(const uint8_t *data, size_t len) {
    Sha256Ctx ctx;
    if (data && len > 0) ctx.Update(data, len);
    return ctx.FinalHex();
}

std::string Sha256HexString(const std::string &s) {
    return Sha256Hex(reinterpret_cast<const uint8_t *>(s.data()), s.size());
}

bool Sha256FileHex(const std::string &path, std::string &out_hex) {
    std::ifstream f(path, std::ios::binary);
    if (!f) return false;
    Sha256Ctx ctx;
    uint8_t buf[16384];
    while (f) {
        f.read(reinterpret_cast<char *>(buf), sizeof(buf));
        std::streamsize n = f.gcount();
        if (n > 0) ctx.Update(buf, size_t(n));
    }
    out_hex = ctx.FinalHex();
    return true;
}

/* ============================================================================
 * 2. Strict UTF-8 Decoder
 * ============================================================================ */

bool DecodeUtf8Strict(const std::string &utf8, std::vector<uint32_t> &out_cp) {
    out_cp.clear();
    out_cp.reserve(utf8.size());
    size_t i = 0;
    const size_t n = utf8.size();
    while (i < n) {
        uint8_t b0 = uint8_t(utf8[i]);
        if (b0 < 0x80u) {
            out_cp.push_back(b0);
            ++i;
        } else if ((b0 & 0xE0u) == 0xC0u) {
            if (i + 1 >= n) return false;
            uint8_t b1 = uint8_t(utf8[i + 1]);
            if ((b1 & 0xC0u) != 0x80u) return false;
            uint32_t cp = (uint32_t(b0 & 0x1Fu) << 6) | uint32_t(b1 & 0x3Fu);
            if (cp < 0x80u) return false; /* overlong */
            out_cp.push_back(cp);
            i += 2;
        } else if ((b0 & 0xF0u) == 0xE0u) {
            if (i + 2 >= n) return false;
            uint8_t b1 = uint8_t(utf8[i + 1]);
            uint8_t b2 = uint8_t(utf8[i + 2]);
            if ((b1 & 0xC0u) != 0x80u || (b2 & 0xC0u) != 0x80u) return false;
            uint32_t cp = (uint32_t(b0 & 0x0Fu) << 12) |
                          (uint32_t(b1 & 0x3Fu) << 6) |
                          uint32_t(b2 & 0x3Fu);
            if (cp < 0x800u || (cp >= 0xD800u && cp <= 0xDFFFu)) return false;
            out_cp.push_back(cp);
            i += 3;
        } else if ((b0 & 0xF8u) == 0xF0u) {
            if (i + 3 >= n) return false;
            uint8_t b1 = uint8_t(utf8[i + 1]);
            uint8_t b2 = uint8_t(utf8[i + 2]);
            uint8_t b3 = uint8_t(utf8[i + 3]);
            if ((b1 & 0xC0u) != 0x80u || (b2 & 0xC0u) != 0x80u || (b3 & 0xC0u) != 0x80u)
                return false;
            uint32_t cp = (uint32_t(b0 & 0x07u) << 18) |
                          (uint32_t(b1 & 0x3Fu) << 12) |
                          (uint32_t(b2 & 0x3Fu) << 6) |
                          uint32_t(b3 & 0x3Fu);
            if (cp < 0x10000u || cp > 0x10FFFFu) return false;
            out_cp.push_back(cp);
            i += 4;
        } else {
            return false;
        }
    }
    return true;
}

std::string NormalizeEnglishForKey(const std::string &raw) {
    std::string out;
    out.reserve(raw.size());
    bool prev_ws = false;
    for (unsigned char c : raw) {
        if (c == '\r') continue;
        if (c == '\n' || c == '\t' || c == ' ') {
            if (!out.empty() && !prev_ws) out.push_back(' ');
            prev_ws = true;
        } else {
            out.push_back(char(c));
            prev_ws = false;
        }
    }
    while (!out.empty() && out.back() == ' ') out.pop_back();
    return out;
}

std::string ContextTextHash16(const std::string &game_id, int npc_id, const std::string &raw) {
    std::string material = game_id + "|" + std::to_string(npc_id) + "|" + NormalizeEnglishForKey(raw);
    return Sha256HexString(material).substr(0, 16);
}

/* ============================================================================
 * 3. Translation Pack Loader & Lookup
 * ============================================================================ */

void TranslationPack::Clear() {
    loaded_ = false;
    game_id_.clear();
    exe_sha256_.clear();
    entry_count_ = 0;
    dlg_pc_.clear();
    dlg_txt_.clear();
    obj_id_.clear();
    obj_name_.clear();
    ui_.clear();
    ui_h_.clear();
    dir_.clear();
}

bool TranslationPack::LoadFromFile(const std::string &path,
                                   const std::string &expected_game_id,
                                   const std::string &expected_exe_sha256,
                                   std::string &out_error) {
    std::ifstream f(path, std::ios::binary);
    if (!f) {
        out_error = "cannot open pack file: " + path;
        Clear();
        return false;
    }
    return LoadFromStream(f, expected_game_id, expected_exe_sha256, out_error);
}

bool TranslationPack::LoadFromStream(std::istream &in,
                                     const std::string &expected_game_id,
                                     const std::string &expected_exe_sha256,
                                     std::string &out_error) {
    Clear();
    std::string line;
    int line_no = 0;
    bool seen_magic = false;

    while (std::getline(in, line)) {
        ++line_no;
        if (!line.empty() && line.back() == '\r') line.pop_back();
        /* Strip optional UTF-8 BOM on line 1 */
        if (line_no == 1 && line.size() >= 3 &&
            uint8_t(line[0]) == 0xEF && uint8_t(line[1]) == 0xBB && uint8_t(line[2]) == 0xBF) {
            line.erase(0, 3);
        }
        if (line.empty()) continue;
        if (line.rfind("# WOU_ZH_PACK v1", 0) == 0) {
            seen_magic = true;
            continue;
        }
        if (line[0] == '#') continue;
        if (line.rfind("@game ", 0) == 0) {
            game_id_ = ToLowerAscii(line.substr(6));
            continue;
        }
        if (line.rfind("@exe_sha256 ", 0) == 0) {
            exe_sha256_ = ToLowerAscii(line.substr(12));
            continue;
        }

        /* Data line: kind \t key \t context \t zh_tw */
        size_t t1 = line.find('\t');
        if (t1 == std::string::npos) {
            out_error = "malformed pack line " + std::to_string(line_no);
            Clear();
            return false;
        }
        size_t t2 = line.find('\t', t1 + 1);
        if (t2 == std::string::npos) {
            out_error = "malformed pack line " + std::to_string(line_no);
            Clear();
            return false;
        }
        size_t t3 = line.find('\t', t2 + 1);
        if (t3 == std::string::npos) {
            out_error = "malformed pack line " + std::to_string(line_no);
            Clear();
            return false;
        }

        std::string kind = line.substr(0, t1);
        std::string key = UnescapePackField(line.substr(t1 + 1, t2 - t1 - 1));
        std::string zh_tw = UnescapePackField(line.substr(t3 + 1));

        std::vector<uint32_t> tmp_cp;
        if (!DecodeUtf8Strict(zh_tw, tmp_cp)) {
            out_error = "invalid UTF-8 at line " + std::to_string(line_no);
            Clear();
            return false;
        }

        if (kind == "dlg_pc") {
            dlg_pc_[ToLowerAscii(key)] = zh_tw;
        } else if (kind == "dlg_txt") {
            dlg_txt_[ToLowerAscii(key)] = zh_tw;
        } else if (kind == "obj_id") {
            try {
                int id = std::stoi(key);
                obj_id_[id] = zh_tw;
            } catch (...) {
                out_error = "invalid obj_id at line " + std::to_string(line_no);
                Clear();
                return false;
            }
        } else if (kind == "obj_name") {
            obj_name_[ToLowerAscii(key)] = zh_tw;
        } else if (kind == "ui") {
            ui_[key] = zh_tw;
        } else if (kind == "ui_h") {
            ui_h_[ToLowerAscii(key)] = zh_tw;
        } else if (kind == "dir") {
            dir_[ToLowerAscii(key)] = zh_tw;
        } else {
            out_error = "unknown entry kind '" + kind + "' at line " + std::to_string(line_no);
            Clear();
            return false;
        }
        ++entry_count_;
    }

    if (!seen_magic) {
        out_error = "missing '# WOU_ZH_PACK v1' header";
        Clear();
        return false;
    }
    if (game_id_ != ToLowerAscii(expected_game_id)) {
        out_error = "pack game_id mismatch: got '" + game_id_ + "', expected '" + expected_game_id + "'";
        Clear();
        return false;
    }
    if (!expected_exe_sha256.empty() && exe_sha256_ != ToLowerAscii(expected_exe_sha256)) {
        out_error = "pack exe_sha256 mismatch";
        Clear();
        return false;
    }

    loaded_ = true;
    return true;
}

bool TranslationPack::LookupDialogue(int npc_id, uint16_t talk_pc,
                                     const std::string &raw_english,
                                     std::string &out_zh) const {
    if (!loaded_) return false;
    char pc_buf[32];
    std::snprintf(pc_buf, sizeof(pc_buf), "%d:%04x", npc_id, unsigned(talk_pc));
    auto it = dlg_pc_.find(pc_buf);
    if (it != dlg_pc_.end()) {
        out_zh = it->second;
        return true;
    }
    std::string hkey = std::to_string(npc_id) + ":" + ContextTextHash16(game_id_, npc_id, raw_english);
    auto it2 = dlg_txt_.find(hkey);
    if (it2 != dlg_txt_.end()) {
        out_zh = it2->second;
        return true;
    }
    /* Shared script wildcard npc_id = -1 */
    std::string wkey = "-1:" + ContextTextHash16(game_id_, -1, raw_english);
    auto it3 = dlg_txt_.find(wkey);
    if (it3 != dlg_txt_.end()) {
        out_zh = it3->second;
        return true;
    }
    return false;
}

bool TranslationPack::LookupObject(int obj_num, const std::string &english_name,
                                   std::string &out_zh) const {
    if (!loaded_) return false;
    auto it = obj_id_.find(obj_num);
    if (it != obj_id_.end()) {
        out_zh = it->second;
        return true;
    }
    std::string low = ToLowerAscii(NormalizeEnglishForKey(english_name));
    auto it2 = obj_name_.find(low);
    if (it2 != obj_name_.end()) {
        out_zh = it2->second;
        return true;
    }
    return false;
}

bool TranslationPack::LookupUi(int window_idx, const std::string &english_fmt,
                               std::string &out_zh) const {
    if (!loaded_) return false;
    std::string wkey = std::to_string(window_idx) + ":" + english_fmt;
    auto it = ui_.find(wkey);
    if (it != ui_.end()) {
        out_zh = it->second;
        return true;
    }
    std::string akey = "*:" + english_fmt;
    auto it2 = ui_.find(akey);
    if (it2 != ui_.end()) {
        out_zh = it2->second;
        return true;
    }
    std::string h16 = Sha256HexString(english_fmt).substr(0, 16);
    std::string whkey = std::to_string(window_idx) + ":" + h16;
    auto it3 = ui_h_.find(whkey);
    if (it3 != ui_h_.end()) {
        out_zh = it3->second;
        return true;
    }
    std::string ahkey = "*:" + h16;
    auto it4 = ui_h_.find(ahkey);
    if (it4 != ui_h_.end()) {
        out_zh = it4->second;
        return true;
    }
    return false;
}

bool TranslationPack::LookupDirection(const std::string &english_dir,
                                      std::string &out_zh) const {
    if (!loaded_) return false;
    auto it = dir_.find(ToLowerAscii(NormalizeEnglishForKey(english_dir)));
    if (it != dir_.end()) {
        out_zh = it->second;
        return true;
    }
    return false;
}

/* ============================================================================
 * 4. Token & Keyword Markup Expansion
 * ============================================================================ */

std::string ExtractKeywordAsciiFromLabel(const std::string &label_utf8) {
    /* Extract ASCII word inside "(...)", e.g. "精靈(spirits)" -> "spirits", "蟻人(Myrmidex)" -> "myrmidex". */
    size_t lp = label_utf8.rfind('(');
    size_t rp = label_utf8.rfind(')');
    std::string raw;
    if (lp != std::string::npos && rp != std::string::npos && rp > lp + 1) {
        raw = label_utf8.substr(lp + 1, rp - lp - 1);
    } else {
        raw = label_utf8;
    }
    std::string out;
    bool prev_sp = false;
    for (unsigned char c : raw) {
        if ((c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '-' || c == '\'') {
            out.push_back(char(std::tolower(c)));
            prev_sp = false;
        } else if (c == ' ' && !out.empty() && !prev_sp) {
            out.push_back(' ');
            prev_sp = true;
        }
    }
    while (!out.empty() && out.back() == ' ') out.pop_back();
    return out;
}

void PopBackUtf8Char(std::string &s) {
    while (!s.empty()) {
        unsigned char b = static_cast<unsigned char>(s.back());
        s.pop_back();
        if ((b & 0xC0u) != 0x80u) break; /* stopped at leading byte */
    }
}

void InputAliasTable::Clear() {
    zh_to_en_.clear();
}

bool InputAliasTable::LoadFromJsonFile(const std::string &path) {
    std::ifstream f(path, std::ios::binary);
    if (!f) return false;
    std::string content((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
    return LoadFromJsonString(content);
}

bool InputAliasTable::LoadFromJsonString(const std::string &json_text) {
    Clear();
    /* Parse the flat "zh_to_en_aliases": { "中文": "english", ... } object cleanly */
    size_t key_pos = json_text.find("\"zh_to_en_aliases\"");
    if (key_pos == std::string::npos) return false;
    size_t brace_open = json_text.find('{', key_pos);
    if (brace_open == std::string::npos) return false;

    auto read_json_str = [&](size_t &p, std::string &out) -> bool {
        while (p < json_text.size() && (json_text[p] == ' ' || json_text[p] == '\t' ||
                                        json_text[p] == '\r' || json_text[p] == '\n' ||
                                        json_text[p] == ',' || json_text[p] == ':')) {
            ++p;
        }
        if (p >= json_text.size() || json_text[p] != '"') return false;
        ++p;
        out.clear();
        while (p < json_text.size() && json_text[p] != '"') {
            if (json_text[p] == '\\' && p + 1 < json_text.size()) {
                ++p;
                char esc = json_text[p];
                if (esc == '"' || esc == '\\' || esc == '/') out.push_back(esc);
                else if (esc == 'n') out.push_back('\n');
                else if (esc == 't') out.push_back('\t');
                else out.push_back(esc);
            } else {
                out.push_back(json_text[p]);
            }
            ++p;
        }
        if (p >= json_text.size() || json_text[p] != '"') return false;
        ++p;
        return true;
    };

    size_t pos = brace_open + 1;
    while (pos < json_text.size()) {
        while (pos < json_text.size() && (json_text[pos] == ' ' || json_text[pos] == '\t' ||
                                          json_text[pos] == '\r' || json_text[pos] == '\n' ||
                                          json_text[pos] == ',')) {
            ++pos;
        }
        if (pos >= json_text.size() || json_text[pos] == '}') break;
        std::string k, v;
        if (!read_json_str(pos, k)) break;
        if (!read_json_str(pos, v)) break;
        if (!k.empty() && !v.empty()) {
            zh_to_en_[k] = ToLowerAscii(v);
        }
    }
    return !zh_to_en_.empty();
}

bool InputAliasTable::Resolve(const std::string &zh_input, std::string &out_en) const {
    /* Trim whitespace and full-width punctuation */
    std::string trimmed = zh_input;
    while (!trimmed.empty() && (trimmed.front() == ' ' || trimmed.front() == '\t')) trimmed.erase(trimmed.begin());
    while (!trimmed.empty() && (trimmed.back() == ' ' || trimmed.back() == '\t')) trimmed.pop_back();
    if (trimmed.empty()) return false;

    /* Exact match first */
    auto it = zh_to_en_.find(trimmed);
    if (it != zh_to_en_.end()) {
        out_en = it->second;
        return true;
    }

    /* Pure ASCII fallback pass-through */
    bool all_ascii = true;
    for (unsigned char c : trimmed) {
        if (c >= 0x80u) { all_ascii = false; break; }
    }
    if (all_ascii) {
        out_en = ToLowerAscii(trimmed);
        return true;
    }

    /* Longest contained alias match (e.g. "關於精靈" -> "精靈" -> "spirits") */
    size_t best_len = 0;
    std::string best_en;
    for (const auto &kv : zh_to_en_) {
        if (kv.first.size() > best_len && trimmed.find(kv.first) != std::string::npos) {
            best_len = kv.first.size();
            best_en = kv.second;
        }
    }
    if (best_len > 0) {
        out_en = best_en;
        return true;
    }
    return false;
}

std::vector<StyledTokenRun> ExpandTemplateToRuns(
    const std::string &tmpl_utf8,
    const TokenContext &ctx,
    SpanStyle default_style) {
    /* Pass 1: expand $P, $N, $G, $Y, $Z, #0..#9 */
    std::string expanded;
    expanded.reserve(tmpl_utf8.size() + 32);
    for (size_t i = 0; i < tmpl_utf8.size(); ++i) {
        char c = tmpl_utf8[i];
        if (c == '$' && i + 1 < tmpl_utf8.size()) {
            char k = char(std::toupper(static_cast<unsigned char>(tmpl_utf8[i + 1])));
            if (k == 'P') { expanded += ctx.var_P; ++i; continue; }
            if (k == 'N') { expanded += ctx.var_N; ++i; continue; }
            if (k == 'G') { expanded += ctx.var_G; ++i; continue; }
            if (k == 'Y') { expanded += ctx.var_Y; ++i; continue; }
            if (k == 'Z') { expanded += ctx.var_Z; ++i; continue; }
        } else if (c == '#' && i + 1 < tmpl_utf8.size()) {
            char k = tmpl_utf8[i + 1];
            if (k >= '0' && k <= '9') {
                expanded += std::to_string(ctx.var_int[k - '0']);
                ++i;
                continue;
            }
        }
        expanded.push_back(c);
    }

    /* Pass 2: parse inline {kw:...} highlight spans with extracted English click keyword */
    std::vector<StyledTokenRun> runs;
    auto push_run = [&](const std::string &txt, SpanStyle st, const std::string &en_kw = "") {
        if (txt.empty()) return;
        if (!runs.empty() && runs.back().style == st && runs.back().en_keyword == en_kw && st != SpanStyle::Keyword) {
            runs.back().utf8 += txt;
        } else {
            runs.push_back({txt, st, en_kw});
        }
    };

    size_t pos = 0;
    while (pos < expanded.size()) {
        size_t kw_start = expanded.find("{kw:", pos);
        if (kw_start == std::string::npos) {
            push_run(expanded.substr(pos), default_style);
            break;
        }
        if (kw_start > pos) {
            push_run(expanded.substr(pos, kw_start - pos), default_style);
        }
        size_t kw_end = expanded.find('}', kw_start + 4);
        if (kw_end == std::string::npos) {
            push_run(expanded.substr(kw_start), default_style);
            break;
        }
        std::string label = expanded.substr(kw_start + 4, kw_end - (kw_start + 4));
        push_run(label, SpanStyle::Keyword, ExtractKeywordAsciiFromLabel(label));
        pos = kw_end + 1;
    }

    return runs;
}

/* ============================================================================
 * 5. Two-Stage Commit Gate & High-Res Layout Engine
 * ============================================================================ */

CommitResult ValidateAndLayout(
    const std::vector<StyledTokenRun> &runs,
    int max_width_px,
    const GlyphMeasurer &measurer,
    int max_lines_cap) {
    CommitResult res;
    if (max_width_px <= 0 || !measurer) {
        res.reject_reason = "invalid layout width or measurer";
        return res;
    }

    /* Stage 1: strict UTF-8 decode + glyph existence check on ALL characters */
    std::vector<StyledChar> flat;
    std::vector<std::string> all_keywords;
    for (const auto &r : runs) {
        std::vector<uint32_t> cps;
        if (!DecodeUtf8Strict(r.utf8, cps)) {
            res.reject_reason = "malformed UTF-8";
            return res;
        }
        uint16_t kw_id = 0;
        if (r.style == SpanStyle::Keyword && !r.en_keyword.empty()) {
            all_keywords.push_back(r.en_keyword);
            kw_id = uint16_t(all_keywords.size());
        }
        for (uint32_t cp : cps) {
            if (cp == '\r') continue;
            if (cp == '\n') {
                flat.push_back({cp, r.style, 0, 0});
                continue;
            }
            if (cp < 0x20u) {
                /* Reject unexpected control chars */
                res.reject_reason = "illegal control char";
                return res;
            }
            GlyphMetrics gm = measurer(cp);
            if (!gm.has_glyph || gm.advance_px <= 0) {
                res.reject_reason = "missing glyph U+" + std::to_string(cp);
                return res;
            }
            flat.push_back({cp, r.style, gm.advance_px, kw_id});
        }
    }

    /* Stage 2: word/CJK wrap into lines */
    StyledLine cur;
    auto flush_line = [&]() {
        cur.keywords = all_keywords;
        res.lines.push_back(std::move(cur));
        cur = StyledLine{};
    };

    size_t i = 0;
    while (i < flat.size()) {
        const StyledChar &sc = flat[i];
        if (sc.cp == '\n') {
            flush_line();
            ++i;
            continue;
        }

        /* Group consecutive ASCII word characters and parenthesized ASCII keywords like (spirits)/(heals)
         * together with any immediately trailing forbidden closing punctuation so '(' never strands at EOL
         * and '。」「' never start a line orphaned after ')'. */
        bool start_paren_kw = (sc.cp == '(' && i + 1 < flat.size() && IsAsciiWordChar(flat[i + 1].cp));
        if (IsAsciiWordChar(sc.cp) || start_paren_kw) {
            size_t j = i;
            int word_w = 0;
            if (start_paren_kw) {
                word_w += flat[j].advance_px;
                ++j;
            }
            while (j < flat.size() && IsAsciiWordChar(flat[j].cp)) {
                word_w += flat[j].advance_px;
                ++j;
            }
            if (start_paren_kw && j < flat.size() && flat[j].cp == ')') {
                word_w += flat[j].advance_px;
                ++j;
            }
            /* Include immediately following line-start-forbidden closing punctuation (e.g. 。」 after (heals)) */
            size_t j_with_punct = j;
            int word_w_with_punct = word_w;
            while (j_with_punct < flat.size() && IsLineStartForbiddenCjkPunct(flat[j_with_punct].cp)) {
                word_w_with_punct += flat[j_with_punct].advance_px;
                ++j_with_punct;
            }
            if (!cur.chars.empty() && cur.width_px + word_w_with_punct > max_width_px &&
                word_w_with_punct <= max_width_px) {
                flush_line();
            }
            for (size_t k = i; k < j_with_punct; ++k) {
                if (!cur.chars.empty() && cur.width_px + flat[k].advance_px > max_width_px) {
                    flush_line();
                }
                cur.chars.push_back(flat[k]);
                cur.width_px += flat[k].advance_px;
            }
            i = j_with_punct;
            continue;
        }

        /* Avoid leading space on a freshly wrapped line */
        if (sc.cp == ' ' && cur.chars.empty()) {
            ++i;
            continue;
        }

        if (!cur.chars.empty() && cur.width_px + sc.advance_px > max_width_px) {
            /* CJK kinsoku: never start a line with closing punctuation (。、，！？」 etc.) */
            if (IsLineStartForbiddenCjkPunct(sc.cp) && cur.chars.size() >= 2) {
                /* Pull back trailing closing punctuation + 1 preceding char onto the new line */
                size_t pull_from = cur.chars.size() - 1;
                while (pull_from > 1 && IsLineStartForbiddenCjkPunct(cur.chars[pull_from].cp)) {
                    --pull_from;
                }
                if (pull_from > 0) {
                    std::vector<StyledChar> moved(cur.chars.begin() + pull_from, cur.chars.end());
                    int moved_w = 0;
                    for (const auto &m : moved) moved_w += m.advance_px;
                    cur.chars.erase(cur.chars.begin() + pull_from, cur.chars.end());
                    cur.width_px -= moved_w;
                    flush_line();
                    for (const auto &m : moved) {
                        cur.chars.push_back(m);
                        cur.width_px += m.advance_px;
                    }
                } else {
                    flush_line();
                }
            } else {
                flush_line();
            }
        }

        cur.chars.push_back(sc);
        cur.width_px += sc.advance_px;
        ++i;

        if (int(res.lines.size()) > max_lines_cap) {
            res.reject_reason = "layout exceeded max_lines_cap";
            res.lines.clear();
            return res;
        }
    }

    if (!cur.chars.empty() || res.lines.empty()) {
        flush_line();
    }

    if (int(res.lines.size()) > max_lines_cap) {
        res.reject_reason = "layout exceeded max_lines_cap";
        res.lines.clear();
        return res;
    }

    res.committed = true;
    return res;
}

/* ============================================================================
 * 6. Persistent Window Overlay State
 * ============================================================================ */

void WindowOverlay::Clear() {
    active = false;
    lines.clear();
    scroll_offset = 0;
    input_echo.clear();
    ime_buffer.clear();
    ime_hint.clear();
    show_cursor = false;
    panel_labels.clear();
}

void WindowOverlay::AppendLines(const std::vector<StyledLine> &new_lines, bool append_inline_if_short, int max_inline_width_px) {
    if (new_lines.empty()) return;
    active = true;
    scroll_offset = 0; /* Snap back to live bottom when new lines arrive */
    size_t start_idx = 0;
    if (append_inline_if_short && !lines.empty() && !new_lines[0].chars.empty() &&
        (max_inline_width_px <= 0 || lines.back().width_px + new_lines[0].width_px <= max_inline_width_px)) {
        /* Append first line inline to current last line ONLY if it fits within max_inline_width_px */
        auto &last = lines.back();
        last.chars.insert(last.chars.end(), new_lines[0].chars.begin(), new_lines[0].chars.end());
        last.width_px += new_lines[0].width_px;
        start_idx = 1;
    }
    for (size_t i = start_idx; i < new_lines.size(); ++i) {
        lines.push_back(new_lines[i]);
    }
    int cap = (max_history_lines > 0) ? std::max(rows, max_history_lines) : rows;
    if (cap > 0 && int(lines.size()) > cap) {
        lines.erase(lines.begin(), lines.begin() + (int(lines.size()) - cap));
    }
}

void WindowOverlay::ScrollUpOne() {
    if (!lines.empty()) {
        lines.erase(lines.begin());
    }
}

void WindowOverlay::UpsertPanelLabel(const PanelLabelSpan &span) {
    active = true;
    for (auto &existing : panel_labels) {
        if (existing.cell_x == span.cell_x && existing.cell_y == span.cell_y) {
            existing = span;
            return;
        }
    }
    panel_labels.push_back(span);
}

/* ============================================================================
 * 7. Supported GOG EXE Version Guard
 * ============================================================================ */

GameVersionMatch IdentifySupportedGameExe(const std::string &exe_sha256) {
    std::string low = ToLowerAscii(exe_sha256);
    if (low == "19d1b76efdd14b70122d99b74243e37456602a34f8123644a37c2f0ef0ff2122") {
        return {true, "se", "se-gog-game-1.6", low, false};
    }
    if (low == "c96758de1fb64ed223ca818762c82039d9420adca1a9d6a06a95ee9c515df8f3") {
        return {true, "md", "md-gog-game", low, false};
    }
    if (low == "764e75a02eb904b5a954706e6fb02c61f29d7f248e8f6dfcc6cbce3be3d5a90e") {
        return {true, "se", "se-gog-launcher", low, true};
    }
    if (low == "15e781a05d2db61cfc72e6ae5c8d84e16767efd6c0300b2bded69d444828c38c") {
        return {true, "md", "md-gog-launcher", low, true};
    }
    return {false, "", "", low, false};
}

} /* namespace wou_zh */
