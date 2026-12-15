import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from theme_manager import (THEMES, REQUIRED_KEYS, LEGACY_THEME_MAP, DEFAULT_THEME_ID,
                           ThemeManager, contrast_ratio)


class FakeDM:
    def __init__(self, **settings):
        self.settings = dict(settings)

    def get_setting(self, key, default=None):
        return self.settings.get(key, default)

    def set_setting(self, key, value):
        self.settings[key] = value


class ThemeTests(unittest.TestCase):
    def test_three_themes_with_complete_keys(self):
        self.assertEqual(set(THEMES), {"defter", "sakin", "karatahta"})
        for tid, th in THEMES.items():
            self.assertEqual(set(th), set(REQUIRED_KEYS), tid)
            self.assertEqual(th["id"], tid)

    def test_defter_values_from_spec(self):
        d = THEMES["defter"]
        self.assertEqual((d["bg_main"], d["bg_card"], d["border"]), ("#FBF7EF", "#FFFFFF", "#EDE5D4"))
        self.assertEqual((d["text_primary"], d["text_secondary"]), ("#1F2A37", "#6E6452"))
        self.assertEqual((d["accent"], d["action"], d["action_hover"]), ("#1F3A5F", "#C8461F", "#B23C19"))
        self.assertEqual((d["danger_text"], d["danger_bg"]), ("#A8331F", "#FBE9E5"))
        self.assertEqual(DEFAULT_THEME_ID, "defter")

    def test_readable_pairs(self):
        pairs = [("text_primary", "bg_main"), ("text_secondary", "bg_main"), ("text_primary", "bg_card"),
                 ("text_secondary", "bg_card"), ("text_primary", "bg_sidebar"),
                 ("action_text", "action"), ("action_text", "action_hover"),
                 ("accent_text", "accent"), ("danger_text", "danger_bg"), ("success_text", "success_bg"),
                 ("input_text", "input_bg"),
                 ("badge_remaining_text", "badge_remaining_bg"), ("badge_picked_text", "badge_picked_bg"),
                 ("badge_exempt_text", "badge_exempt_bg")]
        for tid, th in THEMES.items():
            for fg, bg in pairs:
                self.assertGreaterEqual(contrast_ratio(th[fg], th[bg]), 4.5, (tid, fg, bg))

    def test_contrast_ratio_known_values(self):
        self.assertAlmostEqual(contrast_ratio("#000000", "#FFFFFF"), 21.0, places=1)
        self.assertAlmostEqual(contrast_ratio("#FFFFFF", "#FFFFFF"), 1.0, places=2)

    def test_legacy_theme_ids_map(self):
        for old in ("light", "slate_light", "sunset"):
            self.assertEqual(LEGACY_THEME_MAP[old], "defter")
        for old in ("dark", "midnight", "ocean", "lavender", "chalkboard"):
            self.assertEqual(LEGACY_THEME_MAP[old], "karatahta")
        dm = FakeDM(theme="midnight")
        self.assertEqual(ThemeManager(dm).current_theme_id, "karatahta")
        self.assertEqual(dm.settings["theme"], "karatahta")
        self.assertEqual(ThemeManager(FakeDM(theme="bilinmeyen")).current_theme_id, "defter")
        self.assertEqual(ThemeManager(FakeDM()).current_theme_id, "defter")

    def test_custom_colors_ignored(self):
        tm = ThemeManager(FakeDM(theme="light", custom_bg="#000000", custom_accent="#ff00ff"))
        th = tm.get_theme()
        self.assertEqual(th["bg_main"], "#FBF7EF")
        self.assertEqual(th["accent"], "#1F3A5F")

    def test_failing_listener_is_logged_and_others_still_run(self):
        import io
        from contextlib import redirect_stderr
        tm = ThemeManager(FakeDM())
        calls = []

        def broken():
            raise ValueError("bozuk dinleyici")
        tm.register_callback(broken)
        tm.register_callback(lambda: calls.append(1))
        buf = io.StringIO()
        with redirect_stderr(buf):
            tm.set_theme("sakin")
        self.assertEqual(calls, [1])
        self.assertIn("bozuk dinleyici", buf.getvalue())

    def test_theme_choices(self):
        ids = [tid for tid, _ in ThemeManager(FakeDM()).theme_choices()]
        self.assertEqual(ids, ["defter", "sakin", "karatahta"])


if __name__ == "__main__":
    unittest.main()
