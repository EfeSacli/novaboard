import sys
import traceback

import customtkinter as ctk

# Novaboard - Renk ve tema yönetimi ("Defter" tasarım dili).
# Tüm arayüz renkleri buradaki anahtarlardan gelir; ekran kodu sabit renk yazmaz.

def log_exception():
    """Yakalanan hatayı konsola yazar; penceresiz (konsolsuz) pakette stderr yoksa sessiz kalır."""
    if sys.stderr is not None:
        try:
            traceback.print_exc()
        except Exception:
            pass


REQUIRED_KEYS = (
    "id", "name", "appearance_mode",
    "bg_main", "bg_sidebar", "bg_card", "bg_card_inner", "bg_hover", "border",
    "text_primary", "text_secondary", "text_muted",
    "accent", "accent_hover", "accent_text",
    "action", "action_hover", "action_text",
    "input_bg", "input_border", "input_text",
    "success", "success_hover", "success_bg", "success_text",
    "danger", "danger_hover", "danger_bg", "danger_text",
    "badge_remaining_bg", "badge_remaining_text",
    "badge_picked_bg", "badge_picked_text",
    "badge_exempt_bg", "badge_exempt_text",
    "dot_remaining", "dot_picked", "dot_exempt",
    "paper_line",
)

THEMES = {
    "defter": {
        "id": "defter",
        "name": "Defter",
        "appearance_mode": "Light",
        "bg_main": "#FBF7EF",
        "bg_sidebar": "#F5EFE3",
        "bg_card": "#FFFFFF",
        "bg_card_inner": "#F7F2E8",
        "bg_hover": "#F3ECDD",
        "border": "#EDE5D4",
        "text_primary": "#1F2A37",
        "text_secondary": "#6E6452",
        "text_muted": "#8A7F6C",
        "accent": "#1F3A5F",
        "accent_hover": "#2A4A75",
        "accent_text": "#FFFFFF",
        "action": "#C8461F",
        "action_hover": "#B23C19",
        "action_text": "#FFFFFF",
        "input_bg": "#FFFFFF",
        "input_border": "#E2D8C4",
        "input_text": "#1F2A37",
        "success": "#2E9E6A",
        "success_hover": "#268A5B",
        "success_bg": "#E3F4EA",
        "success_text": "#1D6B47",
        "danger": "#C2412D",
        "danger_hover": "#A8331F",
        "danger_bg": "#FBE9E5",
        "danger_text": "#A8331F",
        "badge_remaining_bg": "#E3F4EA",
        "badge_remaining_text": "#1D6B47",
        "badge_picked_bg": "#F1ECE2",
        "badge_picked_text": "#6E6452",
        "badge_exempt_bg": "#FBEFD9",
        "badge_exempt_text": "#8A5A08",
        "dot_remaining": "#2E9E6A",
        "dot_picked": "#B8AE9C",
        "dot_exempt": "#C98A1B",
        "paper_line": "#E8DFCC",
    },
    "sakin": {
        "id": "sakin",
        "name": "Sakin",
        "appearance_mode": "Light",
        "bg_main": "#FFFFFF",
        "bg_sidebar": "#F5F6F8",
        "bg_card": "#FFFFFF",
        "bg_card_inner": "#F7F8FA",
        "bg_hover": "#EEF0F3",
        "border": "#E5E7EB",
        "text_primary": "#111827",
        "text_secondary": "#4B5563",
        "text_muted": "#6B7280",
        "accent": "#2457D6",
        "accent_hover": "#1D47B3",
        "accent_text": "#FFFFFF",
        "action": "#2457D6",
        "action_hover": "#1D47B3",
        "action_text": "#FFFFFF",
        "input_bg": "#FFFFFF",
        "input_border": "#D1D5DB",
        "input_text": "#111827",
        "success": "#15803D",
        "success_hover": "#166534",
        "success_bg": "#DCFCE7",
        "success_text": "#166534",
        "danger": "#DC2626",
        "danger_hover": "#B91C1C",
        "danger_bg": "#FEE2E2",
        "danger_text": "#991B1B",
        "badge_remaining_bg": "#DCFCE7",
        "badge_remaining_text": "#166534",
        "badge_picked_bg": "#F3F4F6",
        "badge_picked_text": "#4B5563",
        "badge_exempt_bg": "#FEF3C7",
        "badge_exempt_text": "#92400E",
        "dot_remaining": "#16A34A",
        "dot_picked": "#9CA3AF",
        "dot_exempt": "#D97706",
        "paper_line": "#E5E7EB",
    },
    "karatahta": {
        "id": "karatahta",
        "name": "Kara tahta",
        "appearance_mode": "Dark",
        "bg_main": "#203A30",
        "bg_sidebar": "#1A3128",
        "bg_card": "#294638",
        "bg_card_inner": "#1D352B",
        "bg_hover": "#31503F",
        "border": "#3A5A4B",
        "text_primary": "#F4F1E8",
        "text_secondary": "#C9D8CF",
        "text_muted": "#A9BFB3",
        "accent": "#F2C94C",
        "accent_hover": "#E5B935",
        "accent_text": "#2B2410",
        "action": "#F2C94C",
        "action_hover": "#E5B935",
        "action_text": "#2B2410",
        "input_bg": "#1D352B",
        "input_border": "#3A5A4B",
        "input_text": "#F4F1E8",
        "success": "#7FD1A1",
        "success_hover": "#6BC291",
        "success_bg": "#2F5A45",
        "success_text": "#C8F0D7",
        "danger": "#E0796A",
        "danger_hover": "#D0604F",
        "danger_bg": "#4A2A26",
        "danger_text": "#F6C1B8",
        "badge_remaining_bg": "#2F5A45",
        "badge_remaining_text": "#C8F0D7",
        "badge_picked_bg": "#31503F",
        "badge_picked_text": "#C9D8CF",
        "badge_exempt_bg": "#4A3F1E",
        "badge_exempt_text": "#F5DC8A",
        "dot_remaining": "#7FD1A1",
        "dot_picked": "#6E887B",
        "dot_exempt": "#F2C94C",
        "paper_line": "#31503F",
    },
}

DEFAULT_THEME_ID = "defter"

# Eski sürümlerde kaydedilmiş tema kimlikleri
LEGACY_THEME_MAP = {
    "light": "defter",
    "slate_light": "defter",
    "sunset": "defter",
    "dark": "karatahta",
    "midnight": "karatahta",
    "ocean": "karatahta",
    "lavender": "karatahta",
    "chalkboard": "karatahta",
}


def _relative_luminance(hex_color):
    h = hex_color.lstrip("#")
    channels = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        channels.append(c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]


def contrast_ratio(fg, bg):
    """WCAG 2.x kontrast oranı (1.0 - 21.0)."""
    a, b = _relative_luminance(fg), _relative_luminance(bg)
    hi, lo = max(a, b), min(a, b)
    return (hi + 0.05) / (lo + 0.05)


def normalize_theme_id(theme_id):
    if theme_id in THEMES:
        return theme_id
    return LEGACY_THEME_MAP.get(theme_id, DEFAULT_THEME_ID)


class ThemeManager:
    """Pencerelerin ve bileşenlerin renklerini tek bir kaynaktan yönetir."""

    def __init__(self, data_manager):
        self.dm = data_manager
        self.callbacks = []
        saved = self.dm.get_setting("theme", DEFAULT_THEME_ID)
        self._current_theme_id = normalize_theme_id(saved)
        if saved != self._current_theme_id:
            self.dm.set_setting("theme", self._current_theme_id)

    def register_callback(self, callback):
        if callback not in self.callbacks:
            self.callbacks.append(callback)

    def unregister_callback(self, callback):
        if callback in self.callbacks:
            self.callbacks.remove(callback)

    @property
    def current_theme_id(self):
        return self._current_theme_id

    def get_current_theme_id(self):
        return self._current_theme_id

    def theme_choices(self):
        return [(tid, th["name"]) for tid, th in THEMES.items()]

    def get_theme(self):
        return THEMES[self._current_theme_id].copy()

    def set_theme(self, theme_id):
        if theme_id not in THEMES:
            return
        self._current_theme_id = theme_id
        self.dm.set_setting("theme", theme_id)
        self._apply_and_notify()

    def _apply_and_notify(self):
        ctk.set_appearance_mode(self.get_theme()["appearance_mode"])
        for cb in list(self.callbacks):
            try:
                cb()
            except Exception:
                log_exception()
