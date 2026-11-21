/*
 * Standalone C++17 Unit Tests for runtime/dosboxx/wou_zh_core.{h,cpp}
 * Covers P2A Gate requirements: SHA-256, version guard, malformed UTF-8,
 * missing glyph fallback, pack game/hash mismatch, context isolation,
 * token expansion, CJK/ASCII wrap & kinsoku, and overlay lifecycle.
 *
 * SPDX-License-Identifier: GPL-2.0-or-later
 */

#include "../runtime/dosboxx/wou_zh_core.h"

#include <cassert>
#include <iostream>
#include <sstream>

using namespace wou_zh;

static GlyphMetrics SyntheticMeasurer(uint32_t cp) {
    /* Deliberately treat U+E000 (Private Use) as missing glyph for test coverage */
    if (cp == 0xE000u) return {0, false};
    if (cp < 0x80u) return {8, true};   /* ASCII half-width at 2x (16px font) */
    return {16, true};                  /* CJK full-width at 2x (16px font) */
}

static void TestSha256AndVersionGuard() {
    assert(Sha256HexString("") ==
           "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855");
    assert(Sha256HexString("abc") ==
           "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad");

    auto se = IdentifySupportedGameExe("19d1b76efdd14b70122d99b74243e37456602a34f8123644a37c2f0ef0ff2122");
    assert(se.matched && se.game_id == "se" && !se.is_launcher);

    auto md = IdentifySupportedGameExe("c96758de1fb64ed223ca818762c82039d9420adca1a9d6a06a95ee9c515df8f3");
    assert(md.matched && md.game_id == "md" && !md.is_launcher);

    auto se_l = IdentifySupportedGameExe("764e75a02eb904b5a954706e6fb02c61f29d7f248e8f6dfcc6cbce3be3d5a90e");
    assert(se_l.matched && se_l.game_id == "se" && se_l.is_launcher);

    auto md_l = IdentifySupportedGameExe("15e781a05d2db61cfc72e6ae5c8d84e16767efd6c0300b2bded69d444828c38c");
    assert(md_l.matched && md_l.game_id == "md" && md_l.is_launcher);

    auto bad = IdentifySupportedGameExe("0000000000000000000000000000000000000000000000000000000000000000");
    assert(!bad.matched);
    std::cout << "[PASS] TestSha256AndVersionGuard\n";
}

static void TestUtf8StrictAndCommitGate() {
    std::vector<uint32_t> cps;
    assert(DecodeUtf8Strict("繁體中文 Hello!", cps));
    assert(cps.size() == 11);

    /* Malformed UTF-8 must be rejected cleanly */
    std::string bad_utf8 = "Hello ";
    bad_utf8.push_back(char(0xC0));
    bad_utf8.push_back(char(0xAF));
    assert(!DecodeUtf8Strict(bad_utf8, cps));

    std::string trunc_utf8 = "\xE7\xB9";
    assert(!DecodeUtf8Strict(trunc_utf8, cps));

    /* Two-stage commit gate rejects malformed UTF-8 */
    auto r1 = ValidateAndLayout({{bad_utf8, SpanStyle::Normal}}, 288, SyntheticMeasurer);
    assert(!r1.committed);

    /* Two-stage commit gate rejects missing glyph (U+E000 = EE 80 80) */
    std::string missing = "測試\xEE\x80\x80字元";
    auto r2 = ValidateAndLayout({{missing, SpanStyle::Normal}}, 288, SyntheticMeasurer);
    assert(!r2.committed);

    /* Valid mixed CJK + English keyword wraps cleanly without splitting English words */
    TokenContext ctx;
    ctx.var_P = "Avatar";
    ctx.var_N = "Intanya";
    ctx.var_G = "Sir";
    auto runs = ExpandTemplateToRuns(
        "印坦亞是庫拉克部落的薩滿，向{kw:精靈(spirits)}請示並{kw:治療(heals)}傷患。歡迎$P！",
        ctx);
    auto r3 = ValidateAndLayout(runs, 144, SyntheticMeasurer);
    assert(r3.committed);
    assert(r3.lines.size() >= 3);
    for (const auto &ln : r3.lines) {
        assert(ln.width_px <= 144);
        /* First char of wrapped line must not be forbidden CJK punctuation; '(' must not strand at EOL */
        if (!ln.chars.empty()) {
            assert(ln.chars[0].cp != 0xFF0C && ln.chars[0].cp != 0x3002 && ln.chars[0].cp != 0x300D);
            assert(ln.chars.back().cp != '(');
        }
    }
    /* Regression: closing punct immediately after parenthesized ASCII keyword e.g. 治療(heals)。」 */
    auto runs_kw = ExpandTemplateToRuns("「印坦亞向{kw:精靈(spirits)}請示，也為病患與傷者進行{kw:治療(heals)}。」", ctx);
    auto r4 = ValidateAndLayout(runs_kw, 250, SyntheticMeasurer);
    assert(r4.committed);
    for (const auto &ln : r4.lines) {
        if (!ln.chars.empty()) {
            assert(ln.chars[0].cp != 0x3002 && ln.chars[0].cp != 0x300D);
            assert(ln.chars.back().cp != '(');
        }
    }
    std::cout << "[PASS] TestUtf8StrictAndCommitGate\n";
}

static void TestPackLoadingAndContextIsolation() {
    const std::string se_sha = "19d1b76efdd14b70122d99b74243e37456602a34f8123644a37c2f0ef0ff2122";
    const std::string md_sha = "c96758de1fb64ed223ca818762c82039d9420adca1a9d6a06a95ee9c515df8f3";

    std::string h_npc33 = ContextTextHash16("se", 33, "Hello.");
    std::string h_npc9 = ContextTextHash16("se", 9, "Hello.");
    assert(h_npc33 != h_npc9); /* Same English text in different NPCs gets distinct keys */

    std::ostringstream pack_txt;
    pack_txt << "# WOU_ZH_PACK v1\n"
             << "@game se\n"
             << "@exe_sha256 " << se_sha << "\n"
             << "dlg_pc\t33:04ff\tintanya_name\t「印坦亞這個名字已傳承久遠。」\\n\n"
             << "dlg_txt\t33:" << h_npc33 << "\tintanya_hi\t「你好，異鄉人。」\n"
             << "obj_id\t1060\tskin\t獸皮\n"
             << "ui\t2:\\nYou say:\tprompt\t\\n你說：\n"
             << "dir\tSouthwest\tdir\t西南\n";

    TranslationPack pack;
    std::string err;

    /* Wrong game_id must fail cleanly */
    std::istringstream s_wrong_game(pack_txt.str());
    assert(!pack.LoadFromStream(s_wrong_game, "md", md_sha, err));
    assert(!pack.IsLoaded());

    /* Wrong exe sha must fail cleanly */
    std::istringstream s_wrong_sha(pack_txt.str());
    assert(!pack.LoadFromStream(s_wrong_sha, "se", md_sha, err));
    assert(!pack.IsLoaded());

    /* Correct game_id & sha succeeds */
    std::istringstream s_ok(pack_txt.str());
    assert(pack.LoadFromStream(s_ok, "se", se_sha, err));
    assert(pack.IsLoaded() && pack.EntryCount() == 5);

    std::string zh;
    assert(pack.LookupDialogue(33, 0x04FF, "anything", zh));
    assert(zh.find("印坦亞") != std::string::npos);

    /* Context isolation: npc 9 must NOT match npc 33's "Hello." */
    assert(!pack.LookupDialogue(9, 0x0001, "Hello.", zh));
    assert(pack.LookupDialogue(33, 0x0001, "Hello.", zh));

    assert(pack.LookupObject(1060, "skin", zh) && zh == "獸皮");
    assert(pack.LookupUi(2, "\nYou say:", zh) && zh == "\n你說：");
    assert(pack.LookupDirection("Southwest", zh) && zh == "西南");
    std::cout << "[PASS] TestPackLoadingAndContextIsolation\n";
}

static void TestWindowOverlayLifecycle() {
    WindowOverlay win;
    win.origin_x = 2; win.origin_y = 3; win.cols = 18; win.rows = 3;

    auto make_line = [](const std::string &s) {
        auto r = ValidateAndLayout({{s, SpanStyle::Normal}}, 288, SyntheticMeasurer);
        assert(r.committed);
        return r.lines;
    };

    win.AppendLines(make_line("第一行"), false);
    win.AppendLines(make_line("第二行"), false);
    win.AppendLines(make_line("第三行"), false);
    win.AppendLines(make_line("第四行"), false);
    assert(win.active);
    assert(win.lines.size() == 3); /* Automatically scrolled to fit rows=3 */

    /* Panel label upsert & clear */
    PanelLabelSpan lbl;
    lbl.cell_x = 23; lbl.cell_y = 10; lbl.cell_w = 5;
    lbl.line = make_line("裝:")[0];
    win.UpsertPanelLabel(lbl);
    assert(win.panel_labels.size() == 1);
    win.UpsertPanelLabel(lbl);
    assert(win.panel_labels.size() == 1);

    win.Clear();
    assert(!win.active && win.lines.empty() && win.panel_labels.empty());
    std::cout << "[PASS] TestWindowOverlayLifecycle\n";
}

static void TestRealP2PacksLoadCleanly() {
    const std::string se_sha = "19d1b76efdd14b70122d99b74243e37456602a34f8123644a37c2f0ef0ff2122";
    const std::string md_sha = "c96758de1fb64ed223ca818762c82039d9420adca1a9d6a06a95ee9c515df8f3";

    TranslationPack se_pack, md_pack;
    std::string err;
    assert(se_pack.LoadFromFile("translations/se/wou_zhtw.woupack", "se", se_sha, err));
    assert(se_pack.EntryCount() >= 900);
    assert(md_pack.LoadFromFile("translations/md/wou_zhtw.woupack", "md", md_sha, err));
    assert(md_pack.EntryCount() >= 1200);

    /* Verify hashed ui_h lookups work seamlessly through LookupUi */
    std::string zh_ui;
    assert(se_pack.LookupUi(3, "Begin combat!\n", zh_ui) && zh_ui == "戰鬥開始！");
    assert(md_pack.LookupUi(3, "You planted the Martian seed.\n", zh_ui) && zh_ui == "你種下了火星種子。");

    /* Cross-game rejection: SE pack MUST fail when loaded for MD */
    TranslationPack wrong;
    assert(!wrong.LoadFromFile("translations/se/wou_zhtw.woupack", "md", md_sha, err));
    std::cout << "[PASS] TestRealP2PacksLoadCleanly (SE=" << se_pack.EntryCount()
              << ", MD=" << md_pack.EntryCount() << ")\n";
}

static void TestInputAliasAndClickableKeywords() {
    assert(ExtractKeywordAsciiFromLabel("精靈(spirits)") == "spirits");
    assert(ExtractKeywordAsciiFromLabel("蟻人(Myrmidex)") == "myrmidex");
    assert(ExtractKeywordAsciiFromLabel("特里奧洛(Triolo)") == "triolo");

    std::string s = "精靈a";
    PopBackUtf8Char(s);
    assert(s == "精靈");
    PopBackUtf8Char(s);
    assert(s == "精");

    InputAliasTable se_aliases;
    assert(se_aliases.LoadFromJsonFile("translations/se/input_aliases.json"));
    assert(se_aliases.Size() >= 100);
    std::string en;
    assert(se_aliases.Resolve("精靈", en) && en == "spirits");
    assert(se_aliases.Resolve("職業", en) && en == "job");
    assert(se_aliases.Resolve("再見", en) && en == "bye");
    assert(se_aliases.Resolve("請問關於蟻人", en) && en == "myrmidex");
    assert(se_aliases.Resolve("spirits", en) && en == "spirits");

    InputAliasTable md_aliases;
    assert(md_aliases.LoadFromJsonFile("translations/md/input_aliases.json"));
    assert(md_aliases.Resolve("佛洛伊德", en) && en == "freud");
    assert(md_aliases.Resolve("火星", en) && en == "mars");
    assert(!md_aliases.Resolve("庫拉克", en)); /* Cross-game isolation */

    /* Verify clickable kw_idx is preserved through ValidateAndLayout */
    TokenContext ctx;
    auto runs = ExpandTemplateToRuns("請問{kw:精靈(spirits)}與{kw:治療(heals)}", ctx);
    auto cr = ValidateAndLayout(runs, 288, SyntheticMeasurer);
    assert(cr.committed && !cr.lines.empty());
    assert(cr.lines[0].keywords.size() == 2);
    assert(cr.lines[0].keywords[0] == "spirits");
    assert(cr.lines[0].keywords[1] == "heals");

    std::cout << "[PASS] TestInputAliasAndClickableKeywords (SE=" << se_aliases.Size()
              << ", MD=" << md_aliases.Size() << ")\n";
}

int main() {
    TestSha256AndVersionGuard();
    TestUtf8StrictAndCommitGate();
    TestPackLoadingAndContextIsolation();
    TestWindowOverlayLifecycle();
    TestRealP2PacksLoadCleanly();
    TestInputAliasAndClickableKeywords();
    std::cout << "ALL WOU_ZH_CORE C++ UNIT TESTS PASSED!\n";
    return 0;
}
