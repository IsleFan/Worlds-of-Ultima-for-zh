/*
 * Worlds of Ultima Traditional Chinese High-Res Localization
 * Pure C++17 Common Core (wou_zh_core.h)
 *
 * SPDX-License-Identifier: GPL-2.0-or-later
 *
 * Zero DOSBox-X dependencies so this core can be unit-tested standalone
 * and shared across SE and MD runtime adapters.
 */

#ifndef WOU_ZH_CORE_H
#define WOU_ZH_CORE_H

#include <cstdint>
#include <functional>
#include <string>
#include <unordered_map>
#include <vector>

namespace wou_zh {

/* Standalone RFC 6234 SHA-256 */
std::string Sha256Hex(const uint8_t *data, size_t len);
std::string Sha256HexString(const std::string &s);
bool Sha256FileHex(const std::string &path, std::string &out_hex);

/* Strict UTF-8 validation and decoding to UTF-32 codepoints.
 * Rejects overlong forms, truncated sequences, surrogates, and > U+10FFFF. */
bool DecodeUtf8Strict(const std::string &utf8, std::vector<uint32_t> &out_cp);

/* Normalize raw English text for context-aware fingerprint lookup. */
std::string NormalizeEnglishForKey(const std::string &raw);
std::string ContextTextHash16(const std::string &game_id, int npc_id, const std::string &raw);

/* Styled text span (for keyword highlighting in red vs normal ink). */
enum class SpanStyle : uint8_t {
    Normal = 0,
    Keyword = 1,   /* Highlighted @keyword (red) */
    Prompt = 2,    /* Player "You say:" / prompt accent (blue) */
    System = 3     /* System / Look emphasis */
};

struct StyledChar {
    uint32_t cp = 0;
    SpanStyle style = SpanStyle::Normal;
    int advance_px = 0;
    uint16_t kw_idx = 0; /* 1-based index into StyledLine::keywords when style==Keyword */
};

struct StyledLine {
    std::vector<StyledChar> chars;
    std::vector<std::string> keywords; /* English trigger keywords for clickable red spans */
    int width_px = 0;
    bool is_english_fallback = false;
};

struct GlyphMetrics {
    int advance_px = 0;
    bool has_glyph = false;
};

using GlyphMeasurer = std::function<GlyphMetrics(uint32_t cp)>;

/* Live dynamic token context read from guest DGROUP. */
struct TokenContext {
    std::string var_P;  /* $P player name */
    std::string var_N;  /* $N NPC name */
    std::string var_G;  /* $G gender title (MD: Sir/Madam) */
    std::string var_Y;  /* $Y party member / NPC name */
    std::string var_Z;  /* $Z echoed keyword */
    int32_t var_int[10] = {0}; /* #0..#9 */
};

/* Pack entry and translation catalog */
class TranslationPack {
public:
    bool LoadFromFile(const std::string &path,
                      const std::string &expected_game_id,
                      const std::string &expected_exe_sha256,
                      std::string &out_error);

    bool LoadFromStream(std::istream &in,
                        const std::string &expected_game_id,
                        const std::string &expected_exe_sha256,
                        std::string &out_error);

    void Clear();
    bool IsLoaded() const { return loaded_; }
    const std::string &GameId() const { return game_id_; }
    const std::string &ExeSha256() const { return exe_sha256_; }
    size_t EntryCount() const { return entry_count_; }

    bool LookupDialogue(int npc_id, uint16_t talk_pc, const std::string &raw_english,
                        std::string &out_zh) const;
    bool LookupObject(int obj_num, const std::string &english_name,
                      std::string &out_zh) const;
    bool LookupUi(int window_idx, const std::string &english_fmt,
                  std::string &out_zh) const;
    bool LookupDirection(const std::string &english_dir, std::string &out_zh) const;

private:
    bool loaded_ = false;
    std::string game_id_;
    std::string exe_sha256_;
    size_t entry_count_ = 0;

    std::unordered_map<std::string, std::string> dlg_pc_;
    std::unordered_map<std::string, std::string> dlg_txt_;
    std::unordered_map<int, std::string> obj_id_;
    std::unordered_map<std::string, std::string> obj_name_;
    std::unordered_map<std::string, std::string> ui_;
    std::unordered_map<std::string, std::string> ui_h_;
    std::unordered_map<std::string, std::string> dir_;
};

/* Expand dynamic tokens ($P, $N, $G, $Y, $Z, #0..#9) in a translation template
 * and parse inline highlight markers: {kw:顯示詞(english)} or @word. */
struct StyledTokenRun {
    std::string utf8;
    SpanStyle style = SpanStyle::Normal;
    std::string en_keyword; /* Extracted English keyword for clickable red spans */
};

/* Bidirectional Chinese->English keyword alias table (loaded from translations/{se,md}/input_aliases.json). */
class InputAliasTable {
public:
    bool LoadFromJsonFile(const std::string &path);
    bool LoadFromJsonString(const std::string &json_text);
    void Clear();
    bool IsLoaded() const { return !zh_to_en_.empty(); }
    size_t Size() const { return zh_to_en_.size(); }

    /* Resolve a UTF-8 Chinese (or ASCII) input term to its canonical English game keyword. */
    bool Resolve(const std::string &zh_input, std::string &out_en) const;

    /* Lookup a display Traditional Chinese label for an English keyword / 4-char stem. */
    bool LookupDisplayZh(const std::string &en_stem, std::string &out_zh) const;
    size_t DisplayCount() const { return en_to_zh_.size(); }

private:
    std::unordered_map<std::string, std::string> zh_to_en_;
    std::unordered_map<std::string, std::string> en_to_zh_;
    std::unordered_map<std::string, std::string> prefix4_to_zh_;
};

/* Extract ASCII English trigger keyword from a {kw:...} label, e.g. "精靈(spirits)" -> "spirits". */
std::string ExtractKeywordAsciiFromLabel(const std::string &label_utf8);

/* Pop one UTF-8 codepoint from the end of a UTF-8 string (for Backspace in IME buffer). */
void PopBackUtf8Char(std::string &s);

std::vector<StyledTokenRun> ExpandTemplateToRuns(
    const std::string &tmpl_utf8,
    const TokenContext &ctx,
    SpanStyle default_style = SpanStyle::Normal);

/* Two-stage Commit Gate result */
struct CommitResult {
    bool committed = false;
    std::string reject_reason;
    std::vector<StyledLine> lines;
};

/* Validate UTF-8, verify every glyph exists via measurer, and wrap into lines
 * fitting within max_width_px. If ANY validation or glyph check fails,
 * returns committed=false so caller MUST preserve original English drawing. */
CommitResult ValidateAndLayout(
    const std::vector<StyledTokenRun> &runs,
    int max_width_px,
    const GlyphMeasurer &measurer,
    int max_lines_cap = 128);

/* Tight cell-aligned label span for TextWindows[1] (never covers portraits/slots). */
struct PanelLabelSpan {
    int cell_x = 0;      /* absolute 8x8 cell X (0..39) */
    int cell_y = 0;      /* absolute 8x8 cell Y (0..24) */
    int cell_w = 0;      /* width in 8x8 cells */
    int orig_cell_x = 0; /* original guest English cell X (for deferred line-buffer suppression) */
    int orig_cell_y = 0; /* original guest English cell Y */
    int orig_cell_w = 0; /* original guest English width in cells */
    uint8_t bg_pal = 0;
    uint8_t fg_pal = 0;
    bool center = false;
    StyledLine line;
};

/* Persistent high-resolution window state for TextWindows[0..3]. */
struct WindowOverlay {
    bool active = false;
    int origin_x = 0;    /* logical 8x8 cells */
    int origin_y = 0;
    int cols = 0;
    int rows = 0;
    uint8_t bg_pal = 72;
    uint8_t fg_pal = 0;
    uint8_t red_pal = 4;
    uint8_t prompt_pal = 1;

    /* Full-window line stream (used for Window 2 Talk and Window 3 Message Log). */
    std::vector<StyledLine> lines;
    int max_history_lines = 0; /* 0 = clamp to rows; >0 = keep scrollback history up to max(rows, cap) */
    int scroll_offset = 0;     /* 0 = pinned at live bottom; >0 = scrolled up by N lines */
    /* Live suffix on the last line (e.g. player keyword input in CON_gets). */
    std::string input_echo;
    /* Live UTF-8 Chinese IME input buffer (resolved via InputAliasTable on Enter). */
    std::string ime_buffer;
    /* Short transient hint shown when an unknown Chinese alias is submitted. */
    std::string ime_hint;
    bool show_cursor = false;

    /* Per-span tight labels (used for Window 1 Status/Party/Inventory). */
    std::vector<PanelLabelSpan> panel_labels;

    void Clear();
    void AppendLines(const std::vector<StyledLine> &new_lines, bool append_inline_if_short, int max_inline_width_px = 0);
    void ScrollUpOne();
    void UpsertPanelLabel(const PanelLabelSpan &span);
};

/* Known GOG EXE version guard table. */
struct GameVersionMatch {
    bool matched = false;
    std::string game_id;     /* "se" or "md" */
    std::string profile_id;  /* "se-gog-game-1.6", "md-gog-game", "se-gog-launcher", "md-gog-launcher" */
    std::string exe_sha256;
    bool is_launcher = false;
};

GameVersionMatch IdentifySupportedGameExe(const std::string &exe_sha256);

/* Clean-room 9..12-bit LSB-first LZW decompressor for Worlds of Ultima .LZC archives. */
bool LzwDecompressBuffer(const uint8_t *data, size_t len, std::vector<uint8_t> &out);

/* Clean a raw LOOK.LZC string (e.g. "kni/fe\\ves" -> "knife", "\"sandbar&" -> "sandbar"). */
std::string CleanLookLzcSingular(const std::string &raw);

/* LOOK.LZC tile description lookup table (exact GetTileString() lower_bound semantics). */
struct LookTileEntry {
    uint16_t tile_id = 0;
    std::string text;
};

class LookLzcTable {
public:
    bool LoadFromLzcBuffer(const uint8_t *data, size_t len);
    void Clear();
    bool IsLoaded() const { return !entries_.empty(); }
    size_t Size() const { return entries_.size(); }
    std::string LookupTile(uint16_t tile_id) const;

private:
    std::vector<LookTileEntry> entries_;
};

/* TALK.LZC NPC name table (npc_id -> canonical ASCII name from CONVERSE header). */
class TalkNpcNameTable {
public:
    bool LoadFromTalkLzcBuffer(const uint8_t *data, size_t len);
    void Clear();
    bool IsLoaded() const { return !names_.empty(); }
    size_t Size() const { return names_.size(); }
    std::string LookupNpcEn(int npc_id) const;

private:
    std::unordered_map<int, std::string> names_;
};

/* Worlds of Ultima MAP + CHUNKS + MAPTILES.VGA world terrain decoder for Automap.
 * Supports z=0 (1024x1024 surface, 8x8 superchunks of 16x16 chunks) and
 * z=1..5 (256x256 underground levels, 32x32 chunks each). */
class AutomapWorld {
public:
    static constexpr int kSurfaceSize = 1024;
    static constexpr int kUnderSize = 256;
    static constexpr int kNumLevels = 6; /* z = 0..5 */

    bool LoadFromBuffers(
        const uint8_t *map_data, size_t map_len,
        const uint8_t *chunks_data, size_t chunks_len,
        const uint8_t *tileindx_data, size_t tileindx_len,
        const uint8_t *maptiles_data, size_t maptiles_len,
        const uint8_t *pal_data, size_t pal_len);
    void Clear();
    bool IsLoaded() const { return loaded_; }

    uint8_t GetTileAt(int x, int y, int z) const;
    void GetTileRgb(uint8_t tile, uint8_t &r, uint8_t &g, uint8_t &b) const;
    void GetTileQuadRgb(uint8_t tile, int qx, int qy, uint8_t &r, uint8_t &g, uint8_t &b) const;

private:
    bool loaded_ = false;
    std::vector<uint16_t> surface_chunks_;      /* 128 * 128 */
    std::vector<uint16_t> under_chunks_[5];     /* 32 * 32 each */
    std::vector<uint8_t> chunks_;               /* 1024 * 64 */
    uint8_t tile_rgb_[256][3] = {};
    uint8_t tile_quad_rgb_[256][4][3] = {};
};

/* Per-level 4x4-tile Fog of War tracker with compact binary persistence (~10.5 KB). */
class AutomapFogOfWar {
public:
    static constexpr int kCellTiles = 4;
    static constexpr int kSurfaceCells = 256; /* 1024 / 4 */
    static constexpr int kUnderCells = 64;    /* 256 / 4 */
    static constexpr size_t kSurfaceBytes = (kSurfaceCells * kSurfaceCells) / 8; /* 8192 */
    static constexpr size_t kUnderBytes = (kUnderCells * kUnderCells) / 8;       /* 512 */

    AutomapFogOfWar();
    void Clear();
    bool RevealAround(int tile_x, int tile_y, int z, int radius_tiles = 10);
    bool IsExplored(int tile_x, int tile_y, int z) const;
    bool HasAnyExplored(int z) const;
    int ExploredPercentTenth(int z) const; /* 0..1000 (e.g. 32 -> 3.2%) */

    std::vector<uint8_t> Serialize() const;
    bool Deserialize(const uint8_t *data, size_t len);

private:
    std::vector<uint8_t> surf_bits_;
    std::vector<uint8_t> under_bits_[5];
};

} /* namespace wou_zh */

#endif /* WOU_ZH_CORE_H */
