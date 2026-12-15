import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import ui_kit
from ui_kit import resolve_family, load_app_fonts, get_resource_path, FONT_FILE, normalize_user_family


class FontTests(unittest.TestCase):
    def tearDown(self):
        ui_kit.APP_FONT = ui_kit.FALLBACK_FAMILY

    def test_weight_mapping_windows(self):
        self.assertEqual(resolve_family("extrabold", "Nunito", "win32"), ("Nunito ExtraBold", "normal"))
        self.assertEqual(resolve_family("semibold", "Nunito", "win32"), ("Nunito SemiBold", "normal"))
        self.assertEqual(resolve_family("bold", "Nunito", "win32"), ("Nunito", "bold"))
        self.assertEqual(resolve_family("regular", "Nunito", "win32"), ("Nunito", "normal"))

    def test_weight_mapping_non_windows(self):
        self.assertEqual(resolve_family("extrabold", "Nunito", "linux"), ("Nunito", "bold"))
        self.assertEqual(resolve_family("semibold", "Nunito", "linux"), ("Nunito", "bold"))
        self.assertEqual(resolve_family("regular", "Nunito", "linux"), ("Nunito", "normal"))

    def test_weight_mapping_fallback_family(self):
        self.assertEqual(resolve_family("extrabold", "Segoe UI", "win32"), ("Segoe UI", "bold"))
        self.assertEqual(resolve_family("semibold", "Arial", "win32"), ("Arial", "bold"))

    def test_missing_font_falls_back(self):
        fam = load_app_fonts(os.path.join(tempfile.gettempdir(), "novaboard_yok_12345.ttf"))
        self.assertEqual(fam, "Segoe UI" if sys.platform == "win32" else "DejaVu Sans")
        self.assertEqual(ui_kit.APP_FONT, fam)

    def test_font_file_is_bundled(self):
        self.assertTrue(os.path.exists(get_resource_path(FONT_FILE)))

    def test_legacy_user_families_map_to_nunito(self):
        for old in ("Inter", "Consolas", "Roboto", "", None):
            self.assertEqual(normalize_user_family(old), "Nunito")
        self.assertEqual(normalize_user_family("Arial"), "Arial")


if __name__ == "__main__":
    unittest.main()


import re

from theme_manager import THEMES
from ui_kit import (resolve, ellipsize, BTN_PRIMARY, BTN_SECONDARY, BTN_QUIET, BTN_DANGER_SOFT, BTN_SELECTED,
                    CARD, ENTRY, TEXTBOX, OPTION_MENU, SEGMENTED, STATUS_LABELS, BUTTON_KINDS,
                    RADIUS_BUTTON, RADIUS_CARD, ROW_HEIGHT, BUTTON_HEIGHT)


class ComponentTests(unittest.TestCase):
    def test_templates_resolve_in_every_theme(self):
        for th in THEMES.values():
            for tpl in (BTN_PRIMARY, BTN_SECONDARY, BTN_QUIET, BTN_DANGER_SOFT, BTN_SELECTED, CARD, ENTRY,
                        TEXTBOX, OPTION_MENU, SEGMENTED):
                for v in resolve(tpl, th).values():
                    self.assertTrue(v == "transparent" or re.fullmatch(r"#[0-9A-Fa-f]{6}", v), (tpl, v))

    def test_button_kinds_cover_spec(self):
        self.assertEqual(set(BUTTON_KINDS), {"primary", "secondary", "quiet", "danger", "selected"})
        self.assertIs(BUTTON_KINDS["primary"], BTN_PRIMARY)
        self.assertEqual(BTN_PRIMARY["fg_color"], "action")

    def test_shape_constants(self):
        self.assertEqual((RADIUS_BUTTON, RADIUS_CARD, ROW_HEIGHT, BUTTON_HEIGHT), (12, 14, 44, 44))

    def test_status_labels(self):
        self.assertEqual(STATUS_LABELS["remaining"][0], "Sırada")
        self.assertEqual(STATUS_LABELS["picked"][0], "Söz aldı")
        self.assertEqual(STATUS_LABELS["exempt"][0], "Muaf")

    def test_fit_text_to_pixels(self):
        from ui_kit import fit_text
        measure = lambda s: 10 * len(s)  # her karakter 10 px
        self.assertEqual(fit_text("Ayşe Yılmaz", measure, 200), "Ayşe Yılmaz")
        fitted = fit_text("Mehmet Ali Abdurrahmanoğlu", measure, 100)
        self.assertTrue(fitted.endswith("…"))
        self.assertLessEqual(measure(fitted), 100)
        self.assertEqual(fit_text("Mehmet", measure, 5), "…")

    def test_ellipsize(self):
        self.assertEqual(ellipsize("Ayşe Yılmaz", 20), "Ayşe Yılmaz")
        self.assertEqual(ellipsize("Mehmet Ali Abdurrahmanoğlu Karadenizli", 20), "Mehmet Ali Abdurrah…")
        self.assertEqual(len(ellipsize("x" * 50, 20)), 20)
        self.assertEqual(ellipsize("", 5), "")


class RosterSummaryTests(unittest.TestCase):
    def test_summary_line(self):
        from main_window import MainWindow
        self.assertEqual(MainWindow.roster_summary(6, 1, 5, 0), "6 öğrenci  ·  1 söz aldı  ·  5 sırada")
        self.assertEqual(MainWindow.roster_summary(6, 1, 4, 1), "6 öğrenci  ·  1 söz aldı  ·  4 sırada  ·  1 muaf")
