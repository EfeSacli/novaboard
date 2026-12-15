"""Tasarım kurallarını kaynak koddan denetler (SYSTEM_DESIGN_RULES.md)."""
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Depodaki bütün uygulama modülleri (gömülü customtkinter, testler, araçlar ve paketleme betiği hariç)
EXCLUDED_FILES = {"build_exe.py"}
CHECKED_FILES = sorted(
    f for f in os.listdir(ROOT) if f.endswith(".py") and f not in EXCLUDED_FILES
)

# İçerik renkleri (kalem paleti, tahta zeminleri, avatarlar, simge çizimleri) barındıran dosyalar
HEX_ALLOWED_FILES = {"theme_manager.py", "screen_pen.py", "notebook_overlay.py", "vocabulary_game.py",
                     "data_manager.py"}  # data_manager: varsayılan kalem rengi (içerik rengi)
ALLOWED_CAPS = {"PNG", "JSON", "MEB", "TXT", "ETAP", "PDF", "USB", "OK"}

TEXT_LITERAL = re.compile(r"""\btext\s*=\s*f?(["'])(.*?)\1""")
CAPS_WORD = re.compile(r"\b[A-ZÇĞİÖŞÜ]{3,}\b")
HEX = re.compile(r"[\"']#[0-9A-Fa-f]{6}[\"']")


def _read(name):
    with open(os.path.join(ROOT, name), encoding="utf-8") as f:
        return f.read()


class DesignRuleTests(unittest.TestCase):
    def test_no_monospace(self):
        for name in CHECKED_FILES:
            src = _read(name)
            for bad in ("mono_font(", "Consolas", "DejaVu Sans Mono", "MONO_FAMILY"):
                self.assertFalse(bad in src, f"{name}: {bad}")

    def test_no_all_caps_labels(self):
        for name in CHECKED_FILES:
            for lineno, line in enumerate(_read(name).splitlines(), 1):
                for m in TEXT_LITERAL.finditer(line):
                    words = set(CAPS_WORD.findall(m.group(2))) - ALLOWED_CAPS
                    self.assertFalse(words, f"{name}:{lineno}: {m.group(2)!r}")

    def test_no_hex_colors(self):
        for name in CHECKED_FILES:
            if name in HEX_ALLOWED_FILES:
                continue
            hits = [(i, l.strip()) for i, l in enumerate(_read(name).splitlines(), 1) if HEX.search(l)]
            self.assertFalse(hits, f"{name}: {hits[:5]}")

    def test_no_uppercase_shouting_in_strings(self):
        # "::" tutamaç ve "N\\nO\\nV\\nA" gibi dikey harf dizileri yasak
        for name in CHECKED_FILES:
            src = _read(name)
            self.assertFalse('"::::"' in src, name)
            self.assertFalse("N\\nO\\nV\\nA" in src, name)


if __name__ == "__main__":
    unittest.main()


class TransitionalAliasTests(unittest.TestCase):
    def test_old_style_names_are_gone(self):
        import importlib
        import sys
        sys.path.insert(0, ROOT)
        ui_kit = importlib.import_module("ui_kit")
        for name in ("mono_font", "MONO_FAMILY", "BTN_ACCENT", "BTN_SUCCESS", "BTN_INNER", "BTN_CARD",
                     "CARD_INNER", "BTN_DANGER", "OPTION_MENU_INNER"):
            self.assertFalse(hasattr(ui_kit, name), name)
        for name in CHECKED_FILES:
            src = _read(name)
            for old in ("BTN_ACCENT", "BTN_SUCCESS", "BTN_INNER", "BTN_CARD", "CARD_INNER", "OPTION_MENU_INNER"):
                self.assertNotIn(old, src, f"{name}: {old}")
