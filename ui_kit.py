"""
Novaboard - Ortak arayüz yardımcıları.

Tüm pencerelerde tekrar eden üç şeyi tek yerde toplar:
  * font()       : Nunito tabanlı CTkFont kısayolu (regular / semibold / bold / extrabold)
  * Stil şablonları (BTN_*, CARD, ...) : widget özelliği -> tema anahtarı eşlemesi
  * ThemedMixin  : Widget'ları bir stil şablonuyla kaydeder; tema değişince hepsini yeniden boyar

Stil şablonu örneği:  {"fg_color": "action", "text_color": "action_text"}
  - Değer bir tema anahtarıysa (theme_manager.THEMES içindeki) o temanın rengi kullanılır.
  - Değer "#" ile başlıyorsa veya "transparent" ise olduğu gibi kullanılır.
"""
import os
import sys
import tkinter as tk

import customtkinter as ctk


def get_resource_path(relative_path):
    """Kaynak dosyanın (simge vb.) yolunu bulur; hem kaynak koddan hem PyInstaller paketinden çalışır."""
    base_path = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    for candidate in (os.path.join(base_path, relative_path), os.path.join(os.getcwd(), relative_path)):
        if os.path.exists(candidate):
            return candidate
    return relative_path


# Açık bir diyalog (kaydet / renk seç / onay) varken "her zaman üstte" bekçileri durur;
# böylece tam ekran kalem katmanları diyalogları örtmez.
_MODAL_DEPTH = [0]


def modal_open():
    return _MODAL_DEPTH[0] > 0


def run_modal(fn, *args, **kwargs):
    """fn'i (filedialog / messagebox / colorchooser çağrısı) üstte-tutma bekçileri askıdayken çalıştırır."""
    _MODAL_DEPTH[0] += 1
    try:
        return fn(*args, **kwargs)
    finally:
        _MODAL_DEPTH[0] = max(0, _MODAL_DEPTH[0] - 1)


# --- Yazı tipi ---------------------------------------------------------------
# Programla birlikte gelen Nunito kullanılır; yüklenemezse sistem yazısına düşülür.
FONT_FILE = os.path.join("assets", "fonts", "Nunito[wght].ttf")
FALLBACK_FAMILY = "Segoe UI" if sys.platform == "win32" else "DejaVu Sans"
USER_FAMILIES = ("Nunito", "Segoe UI", "Arial", "Tahoma")
APP_FONT = FALLBACK_FAMILY
_USER_FAMILY = ["Nunito"]

# Değişken Nunito dosyası Windows'ta ara ağırlıkları ayrı aile adlarıyla sunar.
_NAMED_WEIGHTS = {"extrabold": "ExtraBold", "semibold": "SemiBold"}


def load_app_fonts(font_path=None):
    """Nunito'yu yükler ve kullanılacak aile adını döndürür (başarısızsa sistem yazısı)."""
    global APP_FONT
    path = font_path or get_resource_path(FONT_FILE)
    family = FALLBACK_FAMILY
    if os.path.isfile(path):
        try:
            if ctk.FontManager.load_font(path):
                family = "Nunito"
        except Exception:
            pass
    APP_FONT = family
    return family


def normalize_user_family(name):
    return name if name in USER_FAMILIES else "Nunito"


def set_user_font_family(name):
    _USER_FAMILY[0] = normalize_user_family(name)


def current_family():
    fam = _USER_FAMILY[0]
    if fam == "Nunito":
        return APP_FONT
    if sys.platform != "win32" and fam == "Segoe UI":
        return FALLBACK_FAMILY
    return fam


def resolve_family(weight, base_family, platform):
    """(aile, tk ağırlığı) döndürür. weight: regular | semibold | bold | extrabold."""
    if weight in _NAMED_WEIGHTS:
        if base_family == "Nunito" and platform == "win32":
            return ("Nunito " + _NAMED_WEIGHTS[weight], "normal")
        return (base_family, "bold")
    return (base_family, "bold" if weight == "bold" else "normal")


def font(size, bold=False, weight=None, **kwargs):
    kwargs.pop("family", None)
    weight = weight or ("bold" if bold else "regular")
    family, tk_weight = resolve_family(weight, current_family(), sys.platform)
    return ctk.CTkFont(family=family, size=size, weight=tk_weight, **kwargs)


# --- Şekil ve ölçüler ---------------------------------------------------------
RADIUS_BUTTON = 12
RADIUS_CARD = 14
ROW_HEIGHT = 44
BUTTON_HEIGHT = 44

# --- Stil şablonları ---------------------------------------------------------
# Ana eylem (mercan): bir ekranda en fazla bir tane.
BTN_PRIMARY = {"fg_color": "action", "hover_color": "action_hover", "text_color": "action_text"}
BTN_SECONDARY = {"fg_color": "bg_card", "hover_color": "bg_hover", "text_color": "text_primary",
                 "border_color": "border"}
BTN_QUIET = {"fg_color": "transparent", "hover_color": "bg_hover", "text_color": "text_secondary"}
BTN_DANGER_SOFT = {"fg_color": "danger_bg", "hover_color": "danger_bg", "text_color": "danger_text"}
# Seçili sınıf, seçili sekme, seçili hap (lacivert)
BTN_SELECTED = {"fg_color": "accent", "hover_color": "accent_hover", "text_color": "accent_text"}

BUTTON_KINDS = {
    "primary": BTN_PRIMARY,
    "secondary": BTN_SECONDARY,
    "quiet": BTN_QUIET,
    "danger": BTN_DANGER_SOFT,
    "selected": BTN_SELECTED,
}

CARD = {"fg_color": "bg_card", "border_color": "border"}

ENTRY = {"fg_color": "input_bg", "border_color": "input_border", "text_color": "input_text",
         "placeholder_text_color": "text_muted"}
TEXTBOX = {"fg_color": "input_bg", "border_color": "input_border", "text_color": "input_text"}

OPTION_MENU = {"fg_color": "bg_card_inner", "text_color": "text_primary", "button_color": "bg_card_inner",
               "button_hover_color": "bg_hover",
               "dropdown_fg_color": "bg_card", "dropdown_text_color": "text_primary",
               "dropdown_hover_color": "bg_hover"}

SEGMENTED = {"fg_color": "bg_card_inner", "selected_color": "accent", "selected_hover_color": "accent_hover",
             "unselected_color": "bg_card_inner", "unselected_hover_color": "bg_hover", "text_color": "text_primary"}

TEXT_PRIMARY = {"text_color": "text_primary"}
TEXT_SECONDARY = {"text_color": "text_secondary"}
TEXT_MUTED = {"text_color": "text_muted"}
TEXT_ACCENT = {"text_color": "accent"}

# Öğrenci durumu: (metin, zemin anahtarı, yazı anahtarı, nokta anahtarı)
STATUS_LABELS = {
    "remaining": ("Sırada", "badge_remaining_bg", "badge_remaining_text", "dot_remaining"),
    "picked": ("Söz aldı", "badge_picked_bg", "badge_picked_text", "dot_picked"),
    "exempt": ("Muaf", "badge_exempt_bg", "badge_exempt_text", "dot_exempt"),
}


def ellipsize(text, max_chars):
    """Uzun metni max_chars karakterde "…" ile keser."""
    text = text or ""
    if len(text) <= max_chars:
        return text
    return text[:max(0, max_chars - 1)] + "…"


def fit_text(text, measure, max_px):
    """Metni, measure(metin) piksel genişliği max_px'i aşmayacak biçimde sonuna "…" koyarak kısaltır."""
    text = text or ""
    if measure(text) <= max_px:
        return text
    lo, hi = 0, len(text)
    while lo < hi:  # sığan en uzun önek (ikili arama)
        mid = (lo + hi + 1) // 2
        if measure(text[:mid].rstrip() + "…") <= max_px:
            lo = mid
        else:
            hi = mid - 1
    return text[:lo].rstrip() + "…"


def resolve(style, theme):
    """Stil şablonunu, verilen temaya göre gerçek configure() argümanlarına çevirir."""
    return {prop: theme.get(value, value) for prop, value in style.items()}


class ThemedMixin:
    """
    Tema değişimini otomatik yöneten karışım sınıfı.
    Kullanım: __init__ içinde self.tm atandıktan sonra widget'ları self.styled(widget, STİL) ile kaydedin
    ve self.tm.register_callback(self.apply_theme) çağırın. Duruma bağlı renkler için apply_theme'i
    genişletip super().apply_theme() çağırın.
    """

    def styled(self, widget, *styles, **extra):
        style = {}
        for s in styles:
            style.update(s)
        style.update(extra)
        if not hasattr(self, "_styled_widgets"):
            self._styled_widgets = []
        self._styled_widgets.append((widget, style))
        widget.configure(**resolve(style, self.tm.get_theme()))
        return widget

    def apply_theme(self):
        t = self.tm.get_theme()
        alive = []
        for widget, style in getattr(self, "_styled_widgets", []):
            if widget.winfo_exists():
                widget.configure(**resolve(style, t))
                alive.append((widget, style))
        self._styled_widgets = alive


def set_window_icon(window, default=False):
    """Pencereye Novaboard simgesini uygular (Windows: .ico, tüm sistemler: .png)."""
    try:
        icon_ico = get_resource_path("icon.ico")
        icon_png = get_resource_path("icon.png")
        if sys.platform == "win32" and os.path.exists(icon_ico):
            try:
                if default:
                    window.iconbitmap(default=icon_ico)
                else:
                    window.iconbitmap(icon_ico)
            except Exception:
                pass
        if os.path.exists(icon_png):
            try:
                window._icon_img = tk.PhotoImage(file=icon_png)
                window.iconphoto(default, window._icon_img)
            except Exception:
                pass
    except Exception:
        pass


def center_window(window, width, height):
    sw, sh = window.winfo_screenwidth(), window.winfo_screenheight()
    try:
        scale = ctk.ScalingTracker.get_window_scaling(window)
    except Exception:
        scale = 1.0
    actual_w = int(round(width * scale))
    actual_h = int(round(height * scale))
    x = max(0, (sw - actual_w) // 2)
    y = max(0, (sh - actual_h) // 2)
    window.geometry(f"{width}x{height}+{x}+{y}")


def paste_into_widget(widget):
    """Panodaki metni CTkTextbox veya CTkEntry içine imleç konumundan yapıştırır."""
    inner = getattr(widget, "_textbox", getattr(widget, "_entry", widget))
    is_text = isinstance(inner, tk.Text)
    try:
        clip = inner.clipboard_get()
    except Exception:
        return "break"
    if not clip:
        return "break"

    inner.focus_set()
    if hasattr(widget, "_entry_focus_in"):
        try:
            widget._entry_focus_in()
        except Exception:
            pass
    try:
        if is_text:
            if inner.tag_ranges("sel"):
                inner.delete("sel.first", "sel.last")
            inner.insert("insert", clip)
            inner.see("insert")
        else:
            if inner.selection_present():
                inner.delete("sel.first", "sel.last")
            inner.insert("insert", clip)
    except Exception:
        pass
    return "break"


def attach_context_menu(widget, theme_manager=None):
    """CTkTextbox ve CTkEntry bileşenlerine sağ tık (Yapıştır / Kopyala / Kes / Tümünü Seç / Temizle) menüsü ekler."""
    inner = getattr(widget, "_textbox", getattr(widget, "_entry", widget))
    is_text = isinstance(inner, tk.Text)

    def _copy():
        try:
            sel = inner.get("sel.first", "sel.last") if (is_text and inner.tag_ranges("sel")) or (not is_text and inner.selection_present()) else ""
            if sel:
                inner.clipboard_clear()
                inner.clipboard_append(sel)
        except Exception:
            pass

    def _cut():
        _copy()
        try:
            if (is_text and inner.tag_ranges("sel")) or (not is_text and inner.selection_present()):
                inner.delete("sel.first", "sel.last")
        except Exception:
            pass

    def _select_all():
        inner.focus_set()
        if is_text:
            inner.tag_add("sel", "1.0", "end-1c")
        else:
            inner.select_range(0, "end")

    def _clear_all():
        inner.focus_set()
        if is_text:
            inner.delete("1.0", "end")
        else:
            inner.delete(0, "end")

    def _show_menu(event):
        inner.focus_set()
        if hasattr(widget, "_entry_focus_in"):
            try:
                widget._entry_focus_in()
            except Exception:
                pass
        t = theme_manager.get_theme() if theme_manager else {}
        if not t:
            from theme_manager import THEMES, DEFAULT_THEME_ID
            t = THEMES[DEFAULT_THEME_ID]
        bg, fg = t["bg_card"], t["text_primary"]
        abg, afg = t["bg_hover"], t["text_primary"]

        menu = tk.Menu(
            inner, tearoff=0, bg=bg, fg=fg, activebackground=abg, activeforeground=afg,
            font=(current_family(), 11), relief="flat", bd=1,
        )
        menu.add_command(label="Yapıştır", command=lambda: paste_into_widget(widget))
        menu.add_command(label="Kopyala", command=_copy)
        menu.add_command(label="Kes", command=_cut)
        menu.add_separator()
        menu.add_command(label="Tümünü Seç", command=_select_all)
        menu.add_command(label="Temizle", command=_clear_all)
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()

    for seq in ("<Button-3>", "<Button-2>"):
        inner.bind(seq, _show_menu, add=True)
    for seq in ("<Control-v>", "<Control-V>", "<Shift-Insert>"):
        inner.bind(seq, lambda _e: paste_into_widget(widget))
    for seq in ("<Control-a>", "<Control-A>"):
        inner.bind(seq, lambda _e: (_select_all(), "break")[1])
    return widget


# --- Ortak bileşenler ---------------------------------------------------------
def button(parent, text, kind="secondary", command=None, theme_manager=None, **kw):
    """Tasarım dilindeki buton. kind: primary | secondary | quiet | danger | selected.
    Tema değişiminde yeniden boyanması için ekranlar sonucu self.styled(btn, BUTTON_KINDS[kind]) ile kaydeder."""
    style = BUTTON_KINDS[kind]
    opts = {
        "text": text,
        "command": command,
        "height": BUTTON_HEIGHT,
        "corner_radius": RADIUS_BUTTON,
        "border_width": 1 if kind == "secondary" else 0,
        "font": font(15, bold=kind in ("primary", "selected", "secondary")),
    }
    opts.update(kw)
    btn = ctk.CTkButton(parent, **opts)
    if theme_manager is not None:
        btn.configure(**resolve(style, theme_manager.get_theme()))
    return btn


def status_chip(parent, status, theme, command=None):
    """Renkli nokta + sade kelime ("Sırada", "Söz aldı", "Muaf") içeren yuvarlak durum etiketi."""
    label, bg_key, fg_key, dot_key = STATUS_LABELS.get(status, STATUS_LABELS["remaining"])
    cursor = "hand2" if command else ""
    chip = ctk.CTkFrame(parent, fg_color=theme[bg_key], corner_radius=13, height=26, cursor=cursor)
    dot = ctk.CTkFrame(chip, width=8, height=8, corner_radius=4, fg_color=theme[dot_key], cursor=cursor)
    dot.pack(side="left", padx=(10, 6), pady=9)
    text = ctk.CTkLabel(chip, text=label, font=font(13, bold=True), text_color=theme[fg_key],
                        height=22, cursor=cursor)
    text.pack(side="left", padx=(0, 12), pady=2)
    if command:
        for w in (chip, dot, text):
            w.bind("<Button-1>", lambda _e: command())
    return chip


def menu_button(parent, items, theme_manager, **kw):
    """"⋯" butonu; tıklanınca temalı bir menü açar. items: [(etiket, fonksiyon) | None (ayraç)]."""
    opts = {"text": "⋯", "width": 40, "height": 40, "corner_radius": RADIUS_BUTTON,
            "font": font(20, bold=True)}
    opts.update(kw)
    btn = ctk.CTkButton(parent, **opts)
    btn.configure(**resolve(BTN_QUIET, theme_manager.get_theme()))

    def _open():
        t = theme_manager.get_theme()
        menu = tk.Menu(btn, tearoff=0, bg=t["bg_card"], fg=t["text_primary"],
                       activebackground=t["bg_hover"], activeforeground=t["text_primary"],
                       font=(current_family(), 12), relief="flat", bd=1)
        for item in items:
            if item is None:
                menu.add_separator()
            else:
                menu.add_command(label=item[0], command=item[1])
        try:
            menu.tk_popup(btn.winfo_rootx(), btn.winfo_rooty() + btn.winfo_height())
        finally:
            menu.grab_release()

    btn.configure(command=_open)
    return btn
