"""Unit tests for the Worlds of Ultima Front-Page Launcher & Per-Game Settings."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from tools import wou_launcher as wl


class TestWouLauncherSettings(unittest.TestCase):
    def test_v2_per_game_roundtrip_independent(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            user_p = Path(td) / "user_settings.json"
            local_p = Path(td) / "local.json"
            local_p.write_text(
                json.dumps(
                    {
                        "gog_se_dir": "C:/Games/SE",
                        "gog_md_dir": "C:/Games/MD",
                        "font_path": "C:/Fonts/test.ttf",
                    }
                ),
                encoding="utf-8",
            )

            cfg = wl.load_settings(user_cfg_path=user_p, local_cfg_path=local_p)
            self.assertEqual(cfg["se"]["game_dir"], "C:/Games/SE")
            self.assertEqual(cfg["md"]["game_dir"], "C:/Games/MD")
            self.assertTrue(cfg["se"]["u7_drag"])
            self.assertTrue(cfg["md"]["u7_autowalk"])

            # Mutate SE and MD independently
            cfg["se"]["u7_drag"] = False
            cfg["se"]["u7_autowalk"] = False
            cfg["se"]["scale"] = "3x"
            cfg["se"]["cheat_debug_keys"] = True
            cfg["md"]["u7_drag"] = True
            cfg["md"]["u7_dblclick"] = False
            cfg["md"]["title_font_path"] = "C:/Fonts/serif.ttf"
            cfg["md"]["backup_saves"] = True
            cfg["md"]["cheat_god_mode"] = True
            cfg["md"]["cheat_noclip"] = True

            wl.save_settings(cfg, user_cfg_path=user_p)
            reloaded = wl.load_settings(user_cfg_path=user_p, local_cfg_path=local_p)

            self.assertFalse(reloaded["se"]["u7_drag"])
            self.assertFalse(reloaded["se"]["u7_autowalk"])
            self.assertEqual(reloaded["se"]["scale"], "3x")
            self.assertTrue(reloaded["se"]["cheat_debug_keys"])
            self.assertFalse(reloaded["se"]["cheat_god_mode"])
            self.assertTrue(reloaded["md"]["u7_drag"])
            self.assertFalse(reloaded["md"]["u7_dblclick"])
            self.assertEqual(reloaded["md"]["title_font_path"], "C:/Fonts/serif.ttf")
            self.assertTrue(reloaded["md"]["backup_saves"])
            self.assertFalse(reloaded["md"]["cheat_debug_keys"])
            self.assertTrue(reloaded["md"]["cheat_god_mode"])
            self.assertTrue(reloaded["md"]["cheat_noclip"])

    def test_v1_flat_settings_backward_compat(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            user_p = Path(td) / "user_settings.json"
            local_p = Path(td) / "local.json"
            user_p.write_text(
                json.dumps(
                    {
                        "scale": "2x",
                        "fullscreen": True,
                        "control_scheme": "classic",
                        "hud_labels": False,
                    }
                ),
                encoding="utf-8",
            )
            cfg = wl.load_settings(user_cfg_path=user_p, local_cfg_path=local_p)
            for gid in ("se", "md"):
                self.assertEqual(cfg[gid]["scale"], "2x")
                self.assertTrue(cfg[gid]["fullscreen"])
                self.assertEqual(cfg[gid]["control_scheme"], "classic")
                self.assertFalse(cfg[gid]["hud_labels"])

    def test_build_launch_command_flags(self) -> None:
        cfg = dict(wl.DEFAULT_GAME_SETTINGS)
        cfg["game_dir"] = "C:/GOG/MD"
        cfg["font_path"] = "C:/Fonts/huninn.ttf"
        cfg["title_font_path"] = "C:/Fonts/NotoSerifTC-VF.ttf"
        cfg["scale"] = "5x"
        cfg["fullscreen"] = True
        cfg["u7_drag"] = False
        cfg["u7_autowalk"] = True
        cfg["u7_dblclick"] = False
        cfg["direct_game"] = True
        cfg["backup_saves"] = True
        cfg["cheat_debug_keys"] = True
        cfg["cheat_god_mode"] = True
        cfg["cheat_noclip"] = False

        cmd = wl.build_launch_command("md", cfg)
        joined = " ".join(cmd)
        self.assertIn("-Game md", joined)
        self.assertIn("-Scale 5x", joined)
        self.assertIn("-Fullscreen", joined)
        self.assertIn("-U7Drag:$false", joined)
        self.assertIn("-U7AutoWalk:$true", joined)
        self.assertIn("-U7DblClick:$false", joined)
        self.assertIn("-CheatDebugKeys:$true", joined)
        self.assertIn("-CheatGodMode:$true", joined)
        self.assertIn("-CheatNoClip:$false", joined)
        self.assertIn("-DirectGame", joined)
        self.assertIn("-BackupSaves", joined)
        self.assertIn("-TitleFontPath C:/Fonts/NotoSerifTC-VF.ttf", joined)


if __name__ == "__main__":
    unittest.main()
