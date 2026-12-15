import os
import sys
import math
import zlib
import struct
import ctypes
from datetime import datetime
import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox, font as tkfont
import customtkinter as ctk

from ui_kit import (
    ThemedMixin, font, set_window_icon, run_modal, modal_open, current_family, resolve_family,
    BTN_SECONDARY, BTN_QUIET, BTN_SELECTED, RADIUS_BUTTON, RADIUS_CARD,
    TEXT_PRIMARY, TEXT_SECONDARY,
)


def _hex_to_rgba(col):
    if not col:
        return None
    if isinstance(col, tuple):
        return col if len(col) == 4 else (*col, 255)
    s = str(col).strip().lstrip("#")
    if len(s) == 6:
        return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)
    return (255, 255, 255, 255)


class _PureRGBAImage:
    """
    Saf Python RGBA 2B Görsel Tamponu (PIL / _imaging.pyd bağımlılığını tamamen ortadan kaldırır;
    Windows 11 Akıllı Uygulama Denetimi / Smart App Control tarafından asla engellenmez).
    """

    def __init__(self, width: int, height: int, buf: bytearray = None):
        self.width = int(width)
        self.height = int(height)
        self.size = (self.width, self.height)
        self.buf = buf if buf is not None else bytearray(self.width * self.height * 4)

    def set_px(self, x: int, y: int, rgba):
        if 0 <= x < self.width and 0 <= y < self.height and rgba is not None:
            idx = (y * self.width + x) * 4
            self.buf[idx] = rgba[0]
            self.buf[idx + 1] = rgba[1]
            self.buf[idx + 2] = rgba[2]
            self.buf[idx + 3] = rgba[3]

    def resize(self, target_size) -> "_PureRGBAImage":
        tw, th = max(1, int(target_size[0])), max(1, int(target_size[1]))
        if tw == self.width and th == self.height:
            return self
        out = bytearray(tw * th * 4)
        sw, sh = self.width, self.height
        src = self.buf
        # 2x2 kutu / alan örneklemeli yumuşatma (supersampling downsample)
        for ty in range(th):
            sy0 = int(ty * sh / th)
            sy1 = min(sh - 1, int((ty + 0.5) * sh / th))
            for tx in range(tw):
                sx0 = int(tx * sw / tw)
                sx1 = min(sw - 1, int((tx + 0.5) * sw / tw))
                p00 = (sy0 * sw + sx0) * 4
                p10 = (sy0 * sw + sx1) * 4
                p01 = (sy1 * sw + sx0) * 4
                p11 = (sy1 * sw + sx1) * 4
                r = (src[p00] + src[p10] + src[p01] + src[p11]) >> 2
                g = (src[p00 + 1] + src[p10 + 1] + src[p01 + 1] + src[p11 + 1]) >> 2
                b = (src[p00 + 2] + src[p10 + 2] + src[p01 + 2] + src[p11 + 2]) >> 2
                a = (src[p00 + 3] + src[p10 + 3] + src[p01 + 3] + src[p11 + 3]) >> 2
                oidx = (ty * tw + tx) * 4
                out[oidx] = r
                out[oidx + 1] = g
                out[oidx + 2] = b
                out[oidx + 3] = a
        return _PureRGBAImage(tw, th, out)

    def to_png_bytes(self) -> bytes:
        w, h = self.width, self.height
        stride = w * 4
        rows = [b"\x00" + bytes(self.buf[y * stride : (y + 1) * stride]) for y in range(h)]

        def chunk(ctype: bytes, data: bytes) -> bytes:
            crc = zlib.crc32(ctype + data) & 0xFFFFFFFF
            return struct.pack("!I", len(data)) + ctype + data + struct.pack("!I", crc)

        ihdr = struct.pack("!IIBBBBB", w, h, 8, 6, 0, 0, 0)
        idat = zlib.compress(b"".join(rows), 6)
        return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")

    def to_photo_image(self) -> tk.PhotoImage:
        return tk.PhotoImage(data=self.to_png_bytes())


class _PureDraw:
    """128x128 koordinat uzayını otomatik olarak hedef _PureRGBAImage boyutuna ölçekleyen saf Python vektör çizici."""

    def __init__(self, img: _PureRGBAImage, virtual_size: int = 128):
        self.img = img
        self.scale = img.width / float(virtual_size)

    def _s(self, v):
        return v * self.scale

    def _draw_disk(self, cx: float, cy: float, r: float, rgba):
        if rgba is None:
            return
        r = max(0.6, r)
        x0 = max(0, int(cx - r - 1))
        x1 = min(self.img.width - 1, int(cx + r + 1))
        y0 = max(0, int(cy - r - 1))
        y1 = min(self.img.height - 1, int(cy + r + 1))
        r2 = r * r
        for y in range(y0, y1 + 1):
            dy = y - cy
            for x in range(x0, x1 + 1):
                dx = x - cx
                if dx * dx + dy * dy <= r2:
                    self.img.set_px(x, y, rgba)

    def line(self, pts, fill=None, width=1, **_kwargs):
        rgba = _hex_to_rgba(fill)
        if rgba is None or len(pts) < 2:
            return
        rad = max(0.6, (width * self.scale) / 2.0)
        for i in range(len(pts) - 1):
            x1, y1 = self._s(pts[i][0]), self._s(pts[i][1])
            x2, y2 = self._s(pts[i + 1][0]), self._s(pts[i + 1][1])
            dist = max(1, int(math.hypot(x2 - x1, y2 - y1) * 2))
            for step in range(dist + 1):
                t = step / float(dist)
                self._draw_disk(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, rad, rgba)

    def rectangle(self, xy, fill=None, outline=None, width=1):
        x1, y1, x2, y2 = [self._s(v) for v in xy]
        ix1, iy1 = max(0, int(min(x1, x2))), max(0, int(min(y1, y2)))
        ix2, iy2 = min(self.img.width - 1, int(max(x1, x2))), min(self.img.height - 1, int(max(y1, y2)))
        fill_rgba = _hex_to_rgba(fill)
        if fill_rgba is not None:
            for y in range(iy1, iy2 + 1):
                for x in range(ix1, ix2 + 1):
                    self.img.set_px(x, y, fill_rgba)
        if outline:
            ox1, oy1, ox2, oy2 = xy
            self.line([(ox1, oy1), (ox2, oy1), (ox2, oy2), (ox1, oy2), (ox1, oy1)], fill=outline, width=max(2, width))

    def rounded_rectangle(self, xy, radius=8, fill=None, outline=None, width=1):
        self.rectangle(xy, fill=fill, outline=outline, width=width)

    def ellipse(self, xy, fill=None, outline=None, width=1):
        x1, y1, x2, y2 = [self._s(v) for v in xy]
        cx, cy = (x1 + x2) / 2.0, (y1 + y2) / 2.0
        rx, ry = max(0.5, abs(x2 - x1) / 2.0), max(0.5, abs(y2 - y1) / 2.0)
        fill_rgba = _hex_to_rgba(fill)
        out_rgba = _hex_to_rgba(outline)
        bw = max(1.0, width * self.scale)
        ix1, iy1 = max(0, int(cx - rx - bw - 1)), max(0, int(cy - ry - bw - 1))
        ix2, iy2 = min(self.img.width - 1, int(cx + rx + bw + 1)), min(self.img.height - 1, int(cy + ry + bw + 1))
        for y in range(iy1, iy2 + 1):
            ny = (y - cy) / ry
            for x in range(ix1, ix2 + 1):
                nx = (x - cx) / rx
                d = nx * nx + ny * ny
                if fill_rgba is not None and d <= 1.0:
                    self.img.set_px(x, y, fill_rgba)
                if out_rgba is not None:
                    irx, iry = max(0.2, rx - bw), max(0.2, ry - bw)
                    idist = ((x - cx) / irx) ** 2 + ((y - cy) / iry) ** 2
                    if d <= 1.05 and idist >= 0.85:
                        self.img.set_px(x, y, out_rgba)

    def polygon(self, pts, fill=None, outline=None, width=3):
        if len(pts) < 3:
            return
        spts = [(self._s(px), self._s(py)) for px, py in pts]
        fill_rgba = _hex_to_rgba(fill)
        if fill_rgba is not None:
            min_y = max(0, int(min(p[1] for p in spts)))
            max_y = min(self.img.height - 1, int(max(p[1] for p in spts)))
            n = len(spts)
            for y in range(min_y, max_y + 1):
                nodes = []
                j = n - 1
                for i in range(n):
                    yi, yj = spts[i][1], spts[j][1]
                    if (yi < y <= yj) or (yj < y <= yi):
                        nodes.append(spts[i][0] + (y - yi) / (yj - yi) * (spts[j][0] - spts[i][0]))
                    j = i
                nodes.sort()
                for k in range(0, len(nodes) - 1, 2):
                    x_start = max(0, int(nodes[k]))
                    x_end = min(self.img.width - 1, int(math.ceil(nodes[k + 1])))
                    for x in range(x_start, x_end + 1):
                        self.img.set_px(x, y, fill_rgba)
        if outline:
            self.line(list(pts) + [pts[0]], fill=outline, width=width)

    def arc(self, xy, start=0, end=360, fill=None, width=4):
        rgba = _hex_to_rgba(fill)
        if rgba is None:
            return
        x1, y1, x2, y2 = [self._s(v) for v in xy]
        cx, cy = (x1 + x2) / 2.0, (y1 + y2) / 2.0
        rx, ry = max(1.0, abs(x2 - x1) / 2.0), max(1.0, abs(y2 - y1) / 2.0)
        rad = max(0.8, (width * self.scale) / 2.0)
        steps = max(24, int(abs(end - start) / 3))
        for i in range(steps + 1):
            ang = math.radians(start + (end - start) * (i / float(steps)))
            px = cx + rx * math.cos(ang)
            py = cy - ry * math.sin(ang)
            self._draw_disk(px, py, rad, rgba)

if sys.platform == "win32":
    user32 = ctypes.windll.user32
else:
    user32 = None

# HWND_TOPMOST (-1) ctypes'a düz int olarak verilirse 64-bit Windows'ta 0x00000000FFFFFFFF olur
# ve SetWindowPos "geçersiz pencere tutamacı" (1400) hatasıyla reddeder: işaretçi olarak geçilmeli.
HWND_TOPMOST = ctypes.c_void_p(-1)

TRANSPARENT_KEY = "#000001"

PALETTE = [
    ("#ef4444", "Kırmızı"),
    ("#2563eb", "Mavi"),
    ("#16a34a", "Yeşil"),
    ("#eab308", "Sarı"),
    ("#f97316", "Turuncu"),
    ("#9333ea", "Mor"),
    ("#0f172a", "Siyah"),
    ("#ffffff", "Beyaz"),
]

THICKNESS_MAP = {
    "İnce": 2.5,
    "Orta": 4.5,
    "Kalın": 8.0,
    "Çok Kalın": 13.0,
}

BOARD_MODES = [
    "Şeffaf Ekran",
    "Beyaz Tahta",
    "Yeşil Tahta",
    "Siyah Tahta",
    "Kareli Tahta",
    "Çizgili Tahta",
]

TOOL_NAMES = {
    "hand": "Fare / Seçim",
    "pen": "Kalem",
    "highlighter": "Fosforlu Kalem",
    "marker": "Tahta Kalemi",
    "eraser": "Bölgesel Silgi",
    "laser": "Lazer İşaretçi",
    "line": "Düz Çizgi",
    "arrow": "Ok Çizimi",
    "rect": "Dikdörtgen",
    "oval": "Çember / Elips",
    "triangle": "Üçgen",
    "text": "Metin Yaz",
}

SHAPE_TOOLS = ("line", "arrow", "rect", "oval", "triangle", "laser")


def _rounded_rect(d, xy, radius=8, **kwargs):
    if hasattr(d, "rounded_rectangle"):
        d.rounded_rectangle(xy, radius=radius, **kwargs)
    else:
        d.rectangle(xy, **kwargs)


def _sentence(text: str) -> str:
    """Kayıtlı değerleri ("Şeffaf Ekran", "Çok Kalın") ekranda cümle düzeninde gösterir."""
    return text[:1] + text[1:].replace("I", "ı").replace("İ", "i").lower() if text else text


def _make_icon(kind: str, size: int = 26, accent_hex: str = "#C8461F", ink: str = "#1F2A37") -> ctk.CTkImage:
    """
    Tek renkli çizgi simgeler (mürekkep rengi). accent_hex yalnızca kalemin ucunda ve renk
    düğmesinin içinde, seçili rengi göstermek için kullanılır.
    Harici C eklentisi (_imaging.pyd) gerektirmeden 2x örnekleme ile çizilir (52x52 -> size).
    """
    img = _PureRGBAImage(52, 52)
    d = _PureDraw(img, virtual_size=128)
    W = 10  # çizgi kalınlığı (128'lik ızgarada)

    def stroke(pts, w=W):
        d.line(pts, fill=ink, width=w)

    if kind == "hand":
        # İmleç oku
        pts = [(36, 18), (36, 98), (56, 80), (70, 108), (84, 101), (70, 74), (96, 74)]
        stroke(pts + [pts[0]])

    elif kind == "pen":
        body = [(38, 82), (84, 36), (100, 52), (54, 98)]
        stroke(body + [body[0]])
        stroke([(76, 44), (92, 60)], 8)
        d.polygon([(38, 82), (54, 98), (24, 108)], fill=accent_hex, outline=ink, width=7)

    elif kind == "highlighter":
        body = [(42, 70), (82, 30), (106, 54), (66, 94)]
        stroke(body + [body[0]])
        nib = [(30, 82), (42, 70), (66, 94), (54, 106)]
        d.polygon(nib, fill=ink, outline=ink, width=6)
        stroke([(20, 114), (52, 114)], 8)

    elif kind == "marker":
        body = [(40, 74), (84, 30), (104, 50), (60, 94)]
        stroke(body + [body[0]])
        d.polygon([(72, 42), (84, 30), (104, 50), (92, 62)], fill=accent_hex, outline=ink, width=6)
        d.polygon([(24, 96), (40, 74), (60, 94), (38, 110)], fill=ink, outline=ink, width=6)

    elif kind == "eraser":
        body = [(22, 78), (66, 34), (104, 72), (60, 116)]
        stroke(body + [body[0]])
        stroke([(44, 56), (82, 94)])
        stroke([(60, 116), (110, 116)], 8)

    elif kind == "shapes":
        stroke([(18, 24), (70, 24), (70, 76), (18, 76), (18, 24)])
        d.ellipse([52, 52, 112, 112], fill=None, outline=ink, width=W)

    elif kind == "line":
        stroke([(26, 102), (102, 26)])
        d.ellipse([16, 92, 36, 112], fill=ink)
        d.ellipse([92, 16, 112, 36], fill=ink)

    elif kind == "arrow":
        stroke([(24, 104), (100, 28)])
        stroke([(64, 26), (102, 26), (102, 64)])

    elif kind == "rect":
        stroke([(20, 30), (108, 30), (108, 98), (20, 98), (20, 30)])

    elif kind == "oval":
        d.ellipse([18, 24, 110, 104], fill=None, outline=ink, width=W)

    elif kind == "triangle":
        stroke([(64, 20), (110, 104), (18, 104), (64, 20)])

    elif kind == "laser":
        d.ellipse([46, 46, 82, 82], fill=accent_hex, outline=ink, width=6)
        for ang in range(0, 360, 45):
            rad = math.radians(ang)
            stroke([(64 + 30 * math.cos(rad), 64 + 30 * math.sin(rad)),
                    (64 + 50 * math.cos(rad), 64 + 50 * math.sin(rad))], 8)

    elif kind == "text":
        stroke([(28, 28), (100, 28)], 12)
        stroke([(64, 28), (64, 104)], 12)
        stroke([(48, 104), (80, 104)], 8)

    elif kind == "palette":
        d.ellipse([20, 20, 108, 108], fill=accent_hex, outline=ink, width=8)

    elif kind == "board":
        stroke([(14, 22), (114, 22), (114, 92), (14, 92), (14, 22)])
        stroke([(64, 92), (64, 112)], 8)
        stroke([(44, 112), (84, 112)], 8)

    elif kind == "curtain":
        stroke([(16, 20), (112, 20), (112, 108), (16, 108), (16, 20)])
        d.rectangle([16, 62, 112, 108], fill=ink)

    elif kind == "undo":
        # Üstten dönen yay; sol uçta aşağı bakan ok başı
        d.arc([30, 30, 106, 106], start=0, end=180, fill=ink, width=W)
        stroke([(106, 68), (106, 98)])
        d.polygon([(10, 62), (50, 62), (30, 92)], fill=ink)

    elif kind == "redo":
        d.arc([22, 30, 98, 106], start=0, end=180, fill=ink, width=W)
        stroke([(22, 68), (22, 98)])
        d.polygon([(78, 62), (118, 62), (98, 92)], fill=ink)

    elif kind == "camera":
        stroke([(16, 40), (112, 40), (112, 106), (16, 106), (16, 40)])
        stroke([(44, 40), (52, 24), (76, 24), (84, 40)], 8)
        d.ellipse([46, 52, 82, 88], fill=None, outline=ink, width=W)

    elif kind == "trash":
        stroke([(20, 32), (108, 32)])
        stroke([(48, 32), (52, 18), (76, 18), (80, 32)], 8)
        stroke([(30, 32), (38, 112), (90, 112), (98, 32)])
        stroke([(54, 52), (55, 92)], 8)
        stroke([(74, 52), (73, 92)], 8)

    resized = img.resize((size, size))
    return ctk.CTkImage(light_image=resized, dark_image=resized, size=(size, size))


class ScreenPenHUD(ThemedMixin, ctk.CTkToplevel):
    """
    Novaboard - Kompakt Dikey Akıllı Tahta Kalemi (Fatih Kalem) Araç Çubuğu.

    Özellikler:
      * Ekranın sol kenarında çok az yer kaplayan (56 px genişliğinde) dikey ikon çubuğu
      * Kalem, Fosforlu Kalem, Silgi, Fare, Şekiller, Renk/Kalınlık ve Tahta için
        özel çizilmiş görsel ikonlar
      * Silgi, Renk/Boyut, Şekiller ve Tahta Modu için yan tarafta açılan ve çizime
        başlandığında otomatik kapanan açılır pencereler (popover)
      * Gerçek bölgesel silgi (yalnızca değdiği 4px'lik parçaları siler) ve ayarlanabilir silgi çapı
    """

    def __init__(self, master, data_manager, sound_player, theme_manager, on_raise_peers=None, on_return_to_main=None,
                 get_peer_windows=None):
        super().__init__(master)
        self.master_win = master
        self.dm = data_manager
        self.sound = sound_player
        self.tm = theme_manager
        self.on_raise_peers = on_raise_peers
        self.on_return_to_main = on_return_to_main
        # Kalem çubuğunun da üstünde kalması gereken diğer HUD pencereleri (ör. çekmece)
        self.get_peer_windows = get_peer_windows

        self.overrideredirect(True)
        set_window_icon(self, default=False)

        # Kompakt dikey çubuk boyutları
        self.bar_width = 56
        self.expanded_height = 468
        self.collapsed_height = 54
        self.margin_left = 8

        self._is_collapsed = False
        self._is_animating_slide = False
        self._active_popover_name = None

        # Çizim ve silgi durumu (Ayarlardan özelleştirilebilir varsayılan renk ve kalınlık)
        self.current_tool = "hand"
        saved_col = self.dm.get_setting("pen_default_color", PALETTE[0][0]) or PALETTE[0][0]
        saved_thk = self.dm.get_setting("pen_default_thickness", "Orta") or "Orta"
        if saved_thk not in THICKNESS_MAP:
            saved_thk = "Orta"
        self.current_color = saved_col
        self.thickness_label = saved_thk
        self.current_width = THICKNESS_MAP[saved_thk]
        self.eraser_radius = int(self.dm.get_setting("pen_eraser_radius", 24) or 24)
        self.board_mode = "Şeffaf Ekran"
        self.curtain_active = False
        self.curtain_y = 260

        self.item_specs = {}
        self.undo_stack = []
        self.redo_stack = []

        self.current_stroke_ids = []
        self._current_erased_specs = []
        self._shape_preview_ids = []
        self._eraser_cursor_id = None
        self._start_x = None
        self._start_y = None
        self._last_x = None
        self._last_y = None
        self._active_text_entry = None
        self._text_blink_id = None

        # Sürükleme durumu
        self._is_dragging = False
        self._drag_start_x = 0
        self._drag_start_y = 0
        self._win_orig_x = 0
        self._win_orig_y = 0
        self._custom_pos_set = False
        self.pos_x = self.margin_left
        self.pos_y = 60
        self._load_or_compute_position()

        # 1. Çizim Katmanı & 2. Giriş Yakalayıcı Katman
        self._setup_canvas_layers()

        # 3. Açılır yan pencere (Popover) ve Ipucu (Tooltip)
        self._setup_popover_window()
        self._setup_tooltip_window()

        # 4. Kompakt Dikey Araç Çubuğu
        self.attributes("-topmost", True)
        self.geometry(f"{self.bar_width}x{self.expanded_height}+{self.pos_x}+{self.pos_y}")
        self._build_icons()
        self._setup_ui()
        self._bind_events()
        self.apply_theme()
        self.tm.register_callback(self.apply_theme)

        self.select_tool("hand", play_sound=False)
        self.after(60, self._ensure_topmost_lock)
        self._start_topmost_watchdog()

    # =========================================================================
    # İKONLAR, POPOVER (AÇILIR PENCERE) VE İPUCU (TOOLTIP)
    # =========================================================================
    # Seçilince mercan zemin + beyaz simgeyle gösterilen araçlar
    SELECTABLE_ICONS = ("hand", "pen", "highlighter", "eraser", "shapes", "text")
    ICON_SIZES = {
        "hand": 24, "pen": 24, "highlighter": 24, "marker": 20, "eraser": 24, "shapes": 24, "line": 20,
        "arrow": 20, "rect": 20, "oval": 20, "triangle": 20, "laser": 20, "text": 22, "palette": 22,
        "board": 24, "curtain": 18, "undo": 16, "redo": 16, "camera": 16, "trash": 16,
    }

    def _build_icons(self):
        t = self.tm.get_theme()
        self._icon_ink = t["text_primary"]
        self._icon_ink_sel = t["action_text"]
        self.icons = {k: _make_icon(k, s, self.current_color, self._icon_ink) for k, s in self.ICON_SIZES.items()}
        self.icons_sel = {k: _make_icon(k, self.ICON_SIZES[k], self.current_color, self._icon_ink_sel)
                          for k in self.SELECTABLE_ICONS}

    def _refresh_color_dependent_icons(self):
        for k in ("pen", "palette", "marker"):
            self.icons[k] = _make_icon(k, self.ICON_SIZES[k], self.current_color, self._icon_ink)
        self.icons_sel["pen"] = _make_icon("pen", self.ICON_SIZES["pen"], self.current_color, self._icon_ink_sel)
        if hasattr(self, "palette_btn"):
            self.palette_btn.configure(image=self.icons["palette"])
        self._refresh_button_Highlights()

    def _setup_popover_window(self):
        self.popover = ctk.CTkToplevel(self)
        self.popover.overrideredirect(True)
        self.popover.attributes("-topmost", True)
        self.popover.withdraw()
        self.popover_frame = self.styled(
            ctk.CTkFrame(self.popover, corner_radius=RADIUS_CARD, border_width=1),
            fg_color="bg_card", border_color="border",
        )
        self.popover_frame.pack(fill="both", expand=True)

    def _get_scaling(self):
        try:
            return ctk.ScalingTracker.get_window_scaling(self)
        except Exception:
            return 1.0

    def _px_font(self, size):
        corr = getattr(ctk.ScalingTracker, "font_size_correction", 1.0)
        return max(10, int(round(size * self._get_scaling() * corr)))

    def _setup_tooltip_window(self):
        t = self.tm.get_theme()
        self.tooltip_win = tk.Toplevel(self)
        self.tooltip_win.overrideredirect(True)
        self.tooltip_win.attributes("-topmost", True)
        self.tooltip_win.configure(bg=t["border"])
        family, weight = resolve_family("semibold", current_family(), sys.platform)
        self.tooltip_lbl = tk.Label(
            self.tooltip_win, text="", bg=t["bg_card"], fg=t["text_primary"],
            font=(family, -self._px_font(13), weight), padx=10, pady=4, bd=0,
        )
        self.tooltip_lbl.pack(padx=1, pady=1)
        self.tooltip_win.withdraw()

    def _restyle_tooltip(self):
        if not hasattr(self, "tooltip_win"):
            return
        t = self.tm.get_theme()
        self.tooltip_win.configure(bg=t["border"])
        self.tooltip_lbl.configure(bg=t["bg_card"], fg=t["text_primary"])

    def _attach_tooltip(self, widget, text_fn):
        def _enter(_e):
            if self._active_popover_name:
                return
            txt = text_fn() if callable(text_fn) else str(text_fn)
            self.tooltip_lbl.configure(text=txt)
            self.tooltip_win.update_idletasks()
            actual_bar_w = max(self.winfo_width(), int(round(self.bar_width * self._get_scaling())))
            rx = self.winfo_rootx() + actual_bar_w + 8
            ry = widget.winfo_rooty() + 6
            self.tooltip_win.geometry(f"+{rx}+{ry}")
            self.tooltip_win.deiconify()
            self.tooltip_win.lift()

        def _leave(_e):
            self.tooltip_win.withdraw()

        widget.bind("<Enter>", _enter, add="+")
        widget.bind("<Leave>", _leave, add="+")

    def close_popover(self):
        self._active_popover_name = None
        if hasattr(self, "popover") and self.popover.winfo_exists():
            self.popover.withdraw()
        self._refresh_button_Highlights()

    def toggle_popover(self, name: str, anchor_widget):
        self.tooltip_win.withdraw()
        if self._active_popover_name == name:
            self.close_popover()
            return

        for child in self.popover_frame.winfo_children():
            child.destroy()

        self._active_popover_name = name
        if name == "eraser":
            self._build_eraser_popover(self.popover_frame)
            w, h = 260, 128
        elif name == "palette":
            self._build_palette_popover(self.popover_frame)
            w, h = 292, 196
        elif name == "shapes":
            self._build_shapes_popover(self.popover_frame)
            w, h = 296, 220
        elif name == "board":
            self._build_board_popover(self.popover_frame)
            w, h = 232, 344
        else:
            return

        self.apply_theme()
        scale = self._get_scaling()
        # Akıllı tahta ölçeğinde (yazı boyutu ayarı) içerik pencere ölçeğinden fazla büyür:
        # panel, içeriğin istediği boyuttan küçük açılmasın.
        try:
            self.popover_frame.update_idletasks()
            w = max(w, int(round(self.popover_frame.winfo_reqwidth() / scale)) + 2)
            h = max(h, int(round(self.popover_frame.winfo_reqheight() / scale)) + 2)
        except Exception:
            pass
        actual_bar_w = max(self.winfo_width(), int(round(self.bar_width * scale)))
        actual_pop_w = int(round(w * scale))
        actual_pop_h = int(round(h * scale))
        gap = max(8, int(round(8 * scale)))
        px = self.winfo_rootx() + actual_bar_w + gap
        if px + actual_pop_w > self._get_screen_width() - 10:
            px = max(10, self.winfo_rootx() - actual_pop_w - gap)
        py = max(10, min(self.winfo_screenheight() - actual_pop_h - 10, anchor_widget.winfo_rooty() - 6))
        self.popover.geometry(f"{w}x{h}+{px}+{py}")
        self.popover.deiconify()
        self.popover.lift()
        self._refresh_button_Highlights()

    def _pop_title(self, parent, text, right_text=None):
        head = ctk.CTkFrame(parent, fg_color="transparent")
        head.pack(fill="x", padx=14, pady=(12, 6))
        self.styled(ctk.CTkLabel(head, text=text, font=font(13, bold=True)), TEXT_PRIMARY).pack(side="left")
        if right_text is not None:
            lbl = self.styled(ctk.CTkLabel(head, text=right_text, font=font(13)), TEXT_SECONDARY)
            lbl.pack(side="right")
            return lbl
        return None

    def _pop_button(self, parent, text, command, selected=False, **kw):
        opts = dict(text=text, height=32, corner_radius=RADIUS_BUTTON - 2, font=font(13, bold=selected),
                    border_width=0 if selected else 1, command=command)
        opts.update(kw)
        return self.styled(ctk.CTkButton(parent, **opts), BTN_SELECTED if selected else BTN_SECONDARY)

    def _build_eraser_popover(self, parent):
        self.eraser_size_label = self._pop_title(parent, "Silgi boyutu", f"{self.eraser_radius} px")

        self.eraser_slider = self.styled(
            ctk.CTkSlider(parent, from_=8, to=90, number_of_steps=82, height=16,
                          command=self._on_eraser_slider_change),
            fg_color="paper_line", progress_color="accent", button_color="accent", button_hover_color="accent_hover",
        )
        self.eraser_slider.set(self.eraser_radius)
        self.eraser_slider.pack(fill="x", padx=14, pady=(2, 10))

        btn_row = ctk.CTkFrame(parent, fg_color="transparent")
        btn_row.pack(fill="x", padx=12, pady=(0, 12))
        for lbl, val in [("Küçük", 12), ("Orta", 26), ("Büyük", 48), ("Dev", 75)]:
            self._pop_button(btn_row, lbl, lambda v=val: self.set_eraser_radius(v), width=52).pack(
                side="left", expand=True, fill="x", padx=2)

    def _build_palette_popover(self, parent):
        t = self.tm.get_theme()
        self._pop_title(parent, "Renk")

        grid = ctk.CTkFrame(parent, fg_color="transparent")
        grid.pack(fill="x", padx=12, pady=(0, 4))
        self.color_buttons = {}
        for idx, (hex_col, _name) in enumerate(PALETTE):
            is_cur = hex_col.lower() == self.current_color.lower()
            b = ctk.CTkButton(
                grid, text="", width=30, height=30, corner_radius=15,
                fg_color=hex_col, hover_color=hex_col,
                border_width=3 if is_cur else 1,
                border_color=t["text_primary"] if is_cur else t["border"],
                command=lambda c=hex_col: (self.select_color(c), self.close_popover()),
            )
            b.grid(row=0, column=idx, padx=2, pady=2)
            self.color_buttons[hex_col] = b

        self.styled(
            ctk.CTkButton(parent, text="Başka renk…", height=28, corner_radius=RADIUS_BUTTON - 2, font=font(13),
                          anchor="w", command=lambda: (self.close_popover(), self.pick_custom_color())),
            BTN_QUIET,
        ).pack(fill="x", padx=12, pady=(0, 4))

        self._pop_title(parent, "Kalınlık")
        w_row = ctk.CTkFrame(parent, fg_color="transparent")
        w_row.pack(fill="x", padx=12, pady=(0, 12))
        self.width_buttons = {}
        for lbl in THICKNESS_MAP:
            wb = ctk.CTkButton(
                w_row, text=_sentence(lbl), height=32, width=52, corner_radius=RADIUS_BUTTON - 2, font=font(13),
                border_width=1, command=lambda l=lbl: (self.select_thickness(l), self.close_popover()),
            )
            wb.pack(side="left", expand=True, fill="x", padx=2)
            self.width_buttons[lbl] = wb

    def _build_shapes_popover(self, parent):
        self._pop_title(parent, "Şekiller")

        items = [
            ("line", "Çizgi"),
            ("arrow", "Ok"),
            ("rect", "Dikdörtgen"),
            ("oval", "Elips"),
            ("triangle", "Üçgen"),
            ("marker", "Tahta kalemi"),
            ("laser", "Lazer işaretçi"),
        ]
        grid = ctk.CTkFrame(parent, fg_color="transparent")
        grid.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        grid.grid_columnconfigure((0, 1), weight=1)

        for idx, (tid, title) in enumerate(items):
            r, c = divmod(idx, 2)
            b = self.styled(
                ctk.CTkButton(
                    grid, text=title, image=self.icons.get(tid), compound="left", anchor="w", height=34,
                    corner_radius=RADIUS_BUTTON - 2, font=font(13),
                    command=lambda t=tid: (self.close_popover(), self.select_tool(t)),
                ),
                BTN_QUIET, text_color="text_primary",
            )
            if idx == len(items) - 1:
                b.grid(row=r, column=0, columnspan=2, padx=2, pady=1, sticky="ew")
            else:
                b.grid(row=r, column=c, padx=2, pady=1, sticky="ew")

    def _build_board_popover(self, parent):
        self._pop_title(parent, "Tahta")

        for mode in BOARD_MODES:
            is_cur = mode == self.board_mode
            self._pop_button(
                parent, _sentence(mode), lambda m=mode: (self.close_popover(), self.set_board_mode(m)),
                selected=is_cur,
                anchor="w",
            ).pack(fill="x", padx=12, pady=2)

        curtain_txt = "Perdeyi kaldır" if self.curtain_active else "Perdeyi indir"
        self._pop_button(
            parent, curtain_txt, lambda: (self.close_popover(), self.toggle_curtain()), selected=self.curtain_active,
            image=self.icons["curtain"], compound="left", anchor="w",
        ).pack(fill="x", padx=12, pady=(8, 12))

    # =========================================================================
    # ÇİZİM VE GİRİŞ KATMANLARI (Çift Katmanlı Mimari)
    # =========================================================================
    def _setup_canvas_layers(self):
        sw = self._get_screen_width()
        sh = self.winfo_screenheight()

        self.draw_win = tk.Toplevel(self.master_win)
        self.draw_win.title("Novaboard Kalem Çizim Katmanı")
        self.draw_win.overrideredirect(True)
        self.draw_win.geometry(f"{sw}x{sh}+0+0")
        self.draw_win.attributes("-topmost", True)
        if sys.platform == "win32":
            try:
                self.draw_win.attributes("-transparentcolor", TRANSPARENT_KEY)
            except Exception:
                pass
        self.draw_win.configure(bg=TRANSPARENT_KEY)

        self.canvas = tk.Canvas(
            self.draw_win, width=sw, height=sh, bg=TRANSPARENT_KEY, highlightthickness=0, bd=0
        )
        self.canvas.pack(fill="both", expand=True)
        self._make_draw_win_clickthrough()

        if sys.platform != "win32":
            self.canvas.bind("<Button-1>", self._on_input_down)
            self.canvas.bind("<B1-Motion>", self._on_input_drag)
            self.canvas.bind("<ButtonRelease-1>", self._on_input_up)
            self.canvas.bind("<Motion>", self._on_input_hover)
            self.canvas.bind("<Button-3>", lambda _e: self.select_tool("hand"))
            self.draw_win.bind("<Escape>", lambda _e: self.select_tool("hand"))

        self.input_win = tk.Toplevel(self.master_win)
        self.input_win.title("Novaboard Kalem Giriş Katmanı")
        self.input_win.overrideredirect(True)
        self.input_win.geometry(f"{sw}x{sh}+0+0")
        self.input_win.attributes("-topmost", True)
        try:
            self.input_win.attributes("-alpha", 0.01)
        except Exception:
            pass
        self.input_win.configure(bg="black")

        self.input_win.bind("<Button-1>", self._on_input_down)
        self.input_win.bind("<B1-Motion>", self._on_input_drag)
        self.input_win.bind("<ButtonRelease-1>", self._on_input_up)
        self.input_win.bind("<Motion>", self._on_input_hover)
        self.input_win.bind("<Button-3>", lambda _e: self.select_tool("hand"))
        self.input_win.bind("<Escape>", lambda _e: self.select_tool("hand"))

        self.draw_win.withdraw()
        self.input_win.withdraw()

    def _make_draw_win_clickthrough(self):
        if sys.platform == "win32" and user32:
            try:
                self.draw_win.update_idletasks()
                hwnd = user32.GetAncestor(self.draw_win.winfo_id(), 2)
                style = user32.GetWindowLongW(hwnd, -20)
                user32.SetWindowLongW(hwnd, -20, style | 0x80000 | 0x20)
            except Exception:
                pass

    def _force_win32_hwnd_topmost(self, win):
        if sys.platform == "win32" and user32:
            try:
                if win and win.winfo_exists() and win.state() != "withdrawn":
                    hwnd = user32.GetAncestor(win.winfo_id(), 2) or win.winfo_id()
                    user32.SetWindowPos(hwnd, HWND_TOPMOST, 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0010)
            except Exception:
                pass

    def _start_topmost_watchdog(self):
        if not self.winfo_exists():
            return
        try:
            if self.state() != "withdrawn":
                self._ensure_topmost_lock()
        except Exception:
            pass
        self.after(450, self._start_topmost_watchdog)

    def _run_dialog(self, fn, *args, **kwargs):
        """
        Kaydet / renk seç / onay diyaloglarını çizim katmanlarının ÜSTÜNDE gösterir:
        bekçiyi askıya alır, tam ekran katmanların 'her zaman üstte' özelliğini geçici kaldırır.
        """
        layers = [w for w in (getattr(self, "draw_win", None), getattr(self, "input_win", None), self) if w]
        input_was_visible = False
        try:
            input_was_visible = self.input_win.winfo_exists() and self.input_win.state() != "withdrawn"
            if input_was_visible:
                self.input_win.withdraw()
        except Exception:
            pass
        for w in layers:
            try:
                if w.winfo_exists():
                    w.attributes("-topmost", False)
            except Exception:
                pass
        kwargs.setdefault("parent", self)
        try:
            return run_modal(fn, *args, **kwargs)
        finally:
            try:
                self._sync_layer_visibility()
            except Exception:
                pass

    def has_drawings(self):
        """Tahtada silinmemiş çizim/metin, tahta zemini veya perde var mı?"""
        return bool(self.item_specs) or self.board_mode != "Şeffaf Ekran" or self.curtain_active

    def confirm_discard_drawings(self):
        """
        Ana menüye dönmeden önce sorar. Dönüş True ise çizimler silinebilir.
        Evet: ekran görüntüsü kaydet ve devam et, Hayır: kaydetmeden devam et, İptal: vazgeç.
        """
        if not self.item_specs:
            return True
        answer = self._run_dialog(
            messagebox.askyesnocancel,
            "Tahtadaki çizimler",
            "Ana menüye dönünce tahtadaki çizimler silinecek.\n\n"
            "Önce ekran görüntüsü olarak kaydedilsin mi?\n\n"
            "Evet: kaydet ve devam et\nHayır: kaydetmeden devam et\nİptal: tahtada kal",
        )
        if answer is None:
            return False
        if answer:
            return self.save_screenshot()
        return True

    def _visible_layer_stack(self):
        """Üstten alta doğru olması gereken pencere sırası (yalnızca görünür olanlar)."""
        stack = []
        if hasattr(self, "popover"):
            stack.append(self.popover)
        if self.get_peer_windows:
            try:
                stack.extend(w for w in self.get_peer_windows() if w is not None)
            except Exception:
                pass
        stack.extend([self, getattr(self, "input_win", None), getattr(self, "draw_win", None)])
        out = []
        for w in stack:
            try:
                if w is not None and w.winfo_exists() and w.state() != "withdrawn":
                    out.append(w)
            except Exception:
                pass
        return out

    def _restack_win32(self, windows):
        """
        Pencereleri tek hamlede doğru sıraya dizer (en üstteki HWND_TOPMOST, diğerleri bir öncekinin
        hemen altına). Sıra zaten doğruysa HİÇBİR ŞEY yapmaz. Eski yöntem her 450 ms'de tam ekran
        tahtayı önce en öne alıp sonra çubuğu/çekmeceyi geri getirdiği için opak tahtada titreme oluyordu.
        """
        hwnds = []
        for w in windows:
            h = user32.GetAncestor(w.winfo_id(), 2) or w.winfo_id()
            hwnds.append(h)
        if not hwnds:
            return

        def _is_topmost(h):
            return bool(user32.GetWindowLongW(h, -20) & 0x00000008)  # WS_EX_TOPMOST

        def _prev(h):
            return user32.GetWindow(h, 3)  # GW_HWNDPREV

        # Bize ait ama sıraya karışmayan küçük pencereler (ipucu balonu) görmezden gelinir
        ignored = set()
        tip = getattr(self, "tooltip_win", None)
        try:
            if tip is not None and tip.winfo_exists():
                ignored.add(user32.GetAncestor(tip.winfo_id(), 2) or tip.winfo_id())
        except Exception:
            pass

        def _is_relevant(h):
            """Görünür, DWM tarafından gizlenmemiş (cloaked) ve 1 pikselden büyük pencere mi?"""
            if h in ignored or not user32.IsWindowVisible(h):
                return False
            try:
                cloaked = ctypes.c_int(0)
                ctypes.windll.dwmapi.DwmGetWindowAttribute(
                    ctypes.c_void_p(h), 14, ctypes.byref(cloaked), ctypes.sizeof(cloaked)
                )  # DWMWA_CLOAKED
                if cloaked.value:
                    return False
            except Exception:
                pass
            rect = (ctypes.c_long * 4)()
            if user32.GetWindowRect(h, rect) and (rect[2] - rect[0] <= 1 or rect[3] - rect[1] <= 1):
                return False
            return True

        def _in_order():
            if not all(_is_topmost(h) for h in hwnds):
                return False
            # En alttaki pencereden yukarı yürü: görünür pencereler tam olarak bizim sıramız olmalı
            expected = list(reversed(hwnds[:-1]))  # alttan üste: input, çubuk, çekmece, popover
            h = _prev(hwnds[-1])
            while h:
                if _is_relevant(h):
                    if not expected or h != expected[0]:
                        return False  # araya ya da en üste yabancı bir pencere girmiş
                    expected.pop(0)
                h = _prev(h)
            return not expected

        if _in_order():
            return

        flags = 0x0001 | 0x0002 | 0x0010  # NOSIZE | NOMOVE | NOACTIVATE
        user32.SetWindowPos(hwnds[0], HWND_TOPMOST, 0, 0, 0, 0, flags)
        for upper, lower in zip(hwnds, hwnds[1:]):
            user32.SetWindowPos(lower, ctypes.c_void_p(upper), 0, 0, 0, 0, flags)

    def _ensure_topmost_lock(self):
        if modal_open():
            return
        try:
            stack = self._visible_layer_stack()
            if sys.platform == "win32" and user32:
                self._restack_win32(stack)
                return
            # Linux/X11: alttan üste doğru yükselt (en üstte olması gereken en son)
            for w in reversed(stack):
                w.attributes("-topmost", True)
                w.lift()
            if self.on_raise_peers and not self.get_peer_windows:
                self.on_raise_peers()
        except Exception:
            pass

    def _sync_layer_visibility(self):
        has_board = self.board_mode != "Şeffaf Ekran"
        has_content = bool(self.item_specs) or has_board or self.curtain_active
        needs_input = (not self._is_collapsed) and (self.current_tool != "hand" or self.curtain_active)

        if sys.platform != "win32":
            # Linux/Pardus X11'de -transparentcolor desteklenmediği için yalnızca çizim/tahta aktifken göster
            if needs_input or has_board or self.curtain_active:
                sw = self._get_screen_width()
                sh = self.winfo_screenheight()
                if has_board:
                    self.canvas.delete("linux_screen_bg")
                    self._linux_bg_photo = None
                elif getattr(self, "_linux_bg_photo", None) is None:
                    self._prepare_linux_transparent_bg()
                self.draw_win.geometry(f"{sw}x{sh}+0+0")
                self.draw_win.deiconify()
                self.draw_win.lift()
            else:
                self.draw_win.withdraw()
                # Bir sonraki çizimde masaüstünün GÜNCEL görüntüsü alınsın (donmuş eski ekran kalmasın)
                self.canvas.delete("linux_screen_bg")
                self._linux_bg_photo = None
            self.input_win.withdraw()
            self._ensure_topmost_lock()
            return

        if has_content or needs_input:
            self.draw_win.deiconify()
        else:
            self.draw_win.withdraw()

        if needs_input and self.state() != "withdrawn":
            self.input_win.deiconify()
        else:
            self.input_win.withdraw()
            self._clear_eraser_cursor()

        self._ensure_topmost_lock()

    def _prepare_linux_transparent_bg(self):
        """Linux/Pardus X11 üzerinde şeffaf ekran modunda masaüstü görüntüsünü hızlıca arka plan olarak yakalar."""
        try:
            from PIL import ImageGrab, ImageTk
            self.draw_win.withdraw()
            self.update_idletasks()
            grabbed = ImageGrab.grab()
            self._linux_bg_photo = ImageTk.PhotoImage(grabbed)
            self.canvas.delete("linux_screen_bg")
            self.canvas.create_image(0, 0, image=self._linux_bg_photo, anchor="nw", tags=("linux_screen_bg",))
            self.canvas.tag_lower("linux_screen_bg")
        except Exception:
            self.canvas.configure(bg="#f8fafc")

    # =========================================================================
    # DİKEY KOMPAKT İKON ÇUBUĞU ARAYÜZÜ
    # =========================================================================
    def _draw_bar_grip(self):
        """Üst tutamaç: 3x2 nokta ızgarası ve altında daralt/aç oku."""
        t = self.tm.get_theme()
        bg = t["bg_sidebar"]
        g = self.drag_grip
        g.delete("all")
        g.configure(bg=bg)
        gw, gh = int(g.cget("width")), int(g.cget("height"))
        s = self._get_scaling()
        r = max(1.2, 1.6 * s)
        for col in (-1, 0, 1):
            for row in (-1, 1):
                cx = gw / 2 + col * 6 * s
                cy = gh / 2 + row * 3 * s
                g.create_oval(cx - r, cy - r, cx + r, cy + r, fill=t["text_muted"], outline="")

        a = self.toggle_btn
        a.delete("all")
        a.configure(bg=bg)
        aw, ah = int(a.cget("width")), int(a.cget("height"))
        cx, cy = aw / 2, ah / 2
        d = 5 * s
        if self._is_collapsed:
            pts = (cx - d, cy - d / 2, cx, cy + d / 2, cx + d, cy - d / 2)
        else:
            pts = (cx - d, cy + d / 2, cx, cy - d / 2, cx + d, cy + d / 2)
        a.create_line(*pts, fill=t["text_primary"], width=max(2, int(round(2.2 * s))), capstyle="round",
                      joinstyle="round")

    def _tool_button(self, parent, icon_key, command, tip, width=44, height=40):
        # Küçük (yan yana iki) düğmelerde büyük yarıçap genişliği zorlar; yarıçap boyuta göre seçilir
        radius = RADIUS_BUTTON if width >= 40 else 4
        btn = ctk.CTkButton(parent, text="", image=self.icons[icon_key], width=width, height=height,
                            corner_radius=radius, border_width=0, command=command)
        self._attach_tooltip(btn, tip)
        return btn

    def _setup_ui(self):
        self.main_container = self.styled(
            ctk.CTkFrame(self, corner_radius=RADIUS_CARD, border_width=1), fg_color="bg_main", border_color="border"
        )
        self.main_container.pack(fill="both", expand=True)

        # 1. Üst tutamaç: taşıma noktaları + daralt/aç oku (her zaman görünür)
        self.top_bar = self.styled(
            ctk.CTkFrame(self.main_container, height=46, corner_radius=RADIUS_BUTTON), fg_color="bg_sidebar"
        )
        self.top_bar.pack(side="top", fill="x", padx=4, pady=4)
        self.top_bar.pack_propagate(False)

        s = self._get_scaling()
        self.drag_grip = tk.Canvas(self.top_bar, width=int(40 * s), height=int(14 * s), highlightthickness=0,
                                   bd=0, cursor="fleur")
        self.drag_grip.pack(side="top", pady=(int(3 * s), 0))
        self._attach_tooltip(self.drag_grip, "Çubuğu taşı")

        self.toggle_btn = tk.Canvas(self.top_bar, width=int(40 * s), height=int(22 * s), highlightthickness=0,
                                    bd=0, cursor="hand2")
        self.toggle_btn.pack(side="top")
        self.toggle_btn.bind("<Button-1>", lambda _e: self.toggle_collapse())
        self._attach_tooltip(self.toggle_btn, lambda: "Çubuğu aç" if self._is_collapsed else "Çubuğu küçült")
        self._draw_bar_grip()

        # 2. Dikey araç listesi (küçültülünce gizlenir)
        self.content_panel = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.content_panel.pack(side="top", fill="both", expand=True, padx=2, pady=(0, 4))

        self.tool_buttons = {}
        primary_tools = [
            ("hand", "Fare", lambda: self._on_primary_tool_click("hand")),
            ("pen", "Kalem (tekrar basınca renk ve kalınlık)", lambda: self._on_pen_button_click("pen")),
            ("highlighter", "Fosforlu kalem", lambda: self._on_pen_button_click("highlighter")),
            ("eraser", lambda: f"Silgi ({self.eraser_radius} px)", self._on_eraser_button_click),
            ("shapes", "Şekiller, ok ve lazer", self._on_shapes_button_click),
            ("text", "Yazı", lambda: self._on_primary_tool_click("text")),
        ]
        for tid, tip, cmd in primary_tools:
            btn = self._tool_button(self.content_panel, tid, cmd, tip)
            btn.pack(side="top", pady=1)
            self.tool_buttons[tid] = btn

        self.styled(ctk.CTkFrame(self.content_panel, height=1, corner_radius=0), fg_color="border").pack(
            fill="x", padx=8, pady=5)

        self.palette_btn = self._tool_button(
            self.content_panel, "palette", lambda: self.toggle_popover("palette", self.palette_btn),
            lambda: f"Renk ve kalınlık ({_sentence(self.thickness_label).lower()})", height=38,
        )
        self.palette_btn.pack(side="top", pady=1)

        self.board_btn = self._tool_button(
            self.content_panel, "board", lambda: self.toggle_popover("board", self.board_btn),
            lambda: f"Tahta: {_sentence(self.board_mode).lower()}", height=38,
        )
        self.board_btn.pack(side="top", pady=1)

        self.styled(ctk.CTkFrame(self.content_panel, height=1, corner_radius=0), fg_color="border").pack(
            fill="x", padx=8, pady=5)

        # Alt hızlı eylemler: geri al / yinele, ekran görüntüsü / temizle (2x2 ızgara; grid dar alanda
        # sütunları eşit küçültür, pack ise ilk düğmeye tam yer verip ikinciyi dışarı iterdi)
        quick = ctk.CTkFrame(self.content_panel, fg_color="transparent")
        quick.pack(fill="x", padx=0, pady=1)
        quick.grid_columnconfigure((0, 1), weight=1, uniform="quick")
        self.undo_btn = self._tool_button(quick, "undo", self.undo_last, "Geri al", width=20, height=30)
        self.redo_btn = self._tool_button(quick, "redo", self.redo_last, "Yinele", width=20, height=30)
        self.shot_btn = self._tool_button(quick, "camera", self.save_screenshot, "Ekran görüntüsü kaydet",
                                          width=20, height=30)
        self.clear_btn = self._tool_button(quick, "trash", self.clear_all, "Bütün çizimleri sil",
                                           width=20, height=30)
        for i, b in enumerate((self.undo_btn, self.redo_btn, self.shot_btn, self.clear_btn)):
            b.grid(row=i // 2, column=i % 2, padx=0, pady=1, sticky="ew")

    def _on_primary_tool_click(self, tool_id: str):
        self.close_popover()
        self.select_tool(tool_id)

    def _on_pen_button_click(self, tool_id: str):
        if self.current_tool == tool_id:
            self.toggle_popover("palette", self.tool_buttons[tool_id])
        else:
            self.close_popover()
            self.select_tool(tool_id)

    def _on_eraser_button_click(self):
        if self.current_tool != "eraser":
            self.select_tool("eraser")
            self.toggle_popover("eraser", self.tool_buttons["eraser"])
        else:
            self.toggle_popover("eraser", self.tool_buttons["eraser"])

    def _on_shapes_button_click(self):
        self.toggle_popover("shapes", self.tool_buttons["shapes"])

    def _bind_events(self):
        self.bind("<FocusOut>", lambda _e: self._ensure_topmost_lock())
        self.bind("<FocusIn>", lambda _e: self._ensure_topmost_lock())

        for w in (self.drag_grip, self.top_bar, self.main_container):
            w.bind("<Button-1>", self._start_drag)
            w.bind("<B1-Motion>", self._on_drag)
            w.bind("<ButtonRelease-1>", self._end_drag)

    # =========================================================================
    # SERBEST TAŞIMA VE EKRAN KONUMU (SOL KENAR DİKEY VARSAYILAN)
    # =========================================================================
    def _load_or_compute_position(self):
        scale = self._get_scaling()
        sw = self._get_screen_width()
        sh = self.winfo_screenheight()
        actual_w = int(round(self.bar_width * scale))
        actual_h = int(round(self.expanded_height * scale))
        saved_x = self.dm.get_setting("pen_pos_x", None)
        saved_y = self.dm.get_setting("pen_pos_y", None)
        if saved_x is not None and saved_y is not None:
            sx, sy = int(saved_x), int(saved_y)
            if 0 <= sx <= max(0, sw - actual_w) and 0 <= sy <= max(0, sh - actual_h):
                self.pos_x = sx
                self.pos_y = sy
                self._custom_pos_set = True
                return
        self.pos_x = int(round(self.margin_left * scale))
        self.pos_y = int(round(60 * scale))
        self._custom_pos_set = False

    def _get_screen_width(self):
        try:
            if sys.platform == "win32" and user32:
                sw = user32.GetSystemMetrics(0)
                if sw > 0:
                    return sw
        except Exception:
            pass
        return self.winfo_screenwidth()

    def _start_drag(self, event):
        self.close_popover()
        self._drag_start_x = event.x_root
        self._drag_start_y = event.y_root
        self._win_orig_x = self.winfo_x()
        self._win_orig_y = self.winfo_y()
        self._is_dragging = True

    def _on_drag(self, event):
        if not self._is_dragging:
            return
        scale = self._get_scaling()
        cur_h = self.collapsed_height if self._is_collapsed else self.expanded_height
        actual_w = int(round(self.bar_width * scale))
        actual_h = int(round(cur_h * scale))
        new_x = max(0, min(self._get_screen_width() - actual_w, self._win_orig_x + event.x_root - self._drag_start_x))
        new_y = max(0, min(self.winfo_screenheight() - actual_h, self._win_orig_y + event.y_root - self._drag_start_y))

        self.pos_x = new_x
        self.pos_y = new_y
        self._custom_pos_set = True
        self.geometry(f"{self.bar_width}x{cur_h}+{new_x}+{new_y}")

    def _end_drag(self, _event):
        self._is_dragging = False
        try:
            self.dm.set_setting("pen_pos_x", self.pos_x)
            self.dm.set_setting("pen_pos_y", self.pos_y)
        except Exception:
            pass

    # =========================================================================
    # DİKEY AÇILMA / KÜÇÜLME ANİMASYONU
    # =========================================================================
    def toggle_collapse(self):
        if self._is_animating_slide:
            return

        self.close_popover()
        self._is_animating_slide = True
        self._is_collapsed = not self._is_collapsed
        self.sound.play_tick()

        start_h = self.expanded_height if self._is_collapsed else self.collapsed_height
        target_h = self.collapsed_height if self._is_collapsed else self.expanded_height
        steps = 8
        cur_step = 0

        if self._is_collapsed:
            self.content_panel.pack_forget()
            self._sync_layer_visibility()

        def _place_at_height(h):
            self.geometry(f"{self.bar_width}x{h}+{self.pos_x}+{self.pos_y}")

        def _step_anim():
            nonlocal cur_step
            cur_step += 1
            eased = 1.0 - (1.0 - cur_step / steps) ** 2
            _place_at_height(int(start_h + (target_h - start_h) * eased))

            if cur_step < steps:
                self.after(16, _step_anim)
            else:
                _place_at_height(target_h)
                self._is_animating_slide = False
                if not self._is_collapsed:
                    self.content_panel.pack(side="top", fill="both", expand=True, padx=2, pady=(0, 4))
                self._draw_bar_grip()
                self._sync_layer_visibility()

        _step_anim()

    def show_pen_hud(self, expand=False):
        self.deiconify()
        if expand and self._is_collapsed:
            self.toggle_collapse()
        else:
            cur_h = self.collapsed_height if self._is_collapsed else self.expanded_height
            self.geometry(f"{self.bar_width}x{cur_h}+{self.pos_x}+{self.pos_y}")
            self._sync_layer_visibility()

    def reset_and_clear(self):
        """Ekrandaki tüm kalem çizimlerini, metinleri, tahta arka planını ve perdeyi tamamen temizler."""
        self._cancel_active_text()
        self.close_popover()
        if hasattr(self, "tooltip_win") and self.tooltip_win.winfo_exists():
            self.tooltip_win.withdraw()
        self._clear_eraser_cursor()
        if hasattr(self, "canvas") and self.canvas.winfo_exists():
            self.canvas.delete("all")
        self.item_specs.clear()
        self.undo_stack.clear()
        self.redo_stack.clear()
        self.current_stroke_ids.clear()
        self._current_erased_specs.clear()
        self._shape_preview_ids.clear()
        self.board_mode = "Şeffaf Ekran"
        self.curtain_active = False
        self.current_tool = "hand"
        self._linux_bg_photo = None
        if hasattr(self, "input_win") and self.input_win.winfo_exists():
            self.input_win.withdraw()
        if hasattr(self, "draw_win") and self.draw_win.winfo_exists():
            self.draw_win.withdraw()
        self._refresh_button_Highlights()

    def hide_pen_hud(self):
        self.reset_and_clear()
        self.withdraw()

    # =========================================================================
    # ARAÇ, RENK, KALINLIK, SİLGİ BOYUTU VE TAHTA SEÇİMLERİ
    # =========================================================================
    def select_tool(self, tool_id, play_sound=True):
        self._commit_active_text()
        self.current_tool = tool_id

        if tool_id in (*SHAPE_TOOLS, "marker") and hasattr(self, "tool_buttons") and "shapes" in self.tool_buttons:
            self.tool_buttons["shapes"].configure(image=self.icons.get(tool_id, self.icons["shapes"]))
        elif hasattr(self, "tool_buttons") and "shapes" in self.tool_buttons:
            self.tool_buttons["shapes"].configure(image=self.icons["shapes"])

        cur_spec = "arrow"
        if tool_id == "eraser":
            cur_spec = "none" if sys.platform == "win32" else "circle"
        elif tool_id == "text":
            cur_spec = "xterm"
        elif tool_id != "hand":
            cur_spec = "tcross"

        for target in (self.input_win, self.canvas):
            try:
                target.configure(cursor=cur_spec)
            except Exception:
                try:
                    target.configure(cursor="tcross")
                except Exception:
                    pass

        if tool_id != "eraser":
            self._clear_eraser_cursor()

        self._refresh_button_Highlights()
        self._sync_layer_visibility()
        if play_sound:
            self.sound.play_tick()

    def select_color(self, hex_color):
        self.current_color = hex_color
        self._refresh_color_dependent_icons()
        if self.current_tool in ("hand", "eraser"):
            self.current_tool = "pen"
            self._clear_eraser_cursor()
        self._refresh_button_Highlights()
        self._sync_layer_visibility()
        if self._active_text_entry is not None:
            self._sync_active_text_preview()
        self.sound.play_tick()

    def pick_custom_color(self):
        result = self._run_dialog(
            colorchooser.askcolor, initialcolor=self.current_color, title="Kalem rengi"
        )
        color = result[1] if result else None
        if color:
            self.select_color(color)
        else:
            self._sync_layer_visibility()

    def select_thickness(self, label):
        if label in THICKNESS_MAP:
            self.thickness_label = label
            self.current_width = THICKNESS_MAP[label]
            self._refresh_button_Highlights()
            self.sound.play_tick()

    def _on_eraser_slider_change(self, val):
        self.eraser_radius = max(8, min(90, int(round(float(val)))))
        if hasattr(self, "eraser_size_label") and self.eraser_size_label.winfo_exists():
            self.eraser_size_label.configure(text=f"{self.eraser_radius} px")
        try:
            self.dm.set_setting("pen_eraser_radius", self.eraser_radius)
        except Exception:
            pass

    def set_eraser_radius(self, radius_px: int):
        self.eraser_radius = max(8, min(90, int(radius_px)))
        if hasattr(self, "eraser_slider") and self.eraser_slider.winfo_exists():
            self.eraser_slider.set(self.eraser_radius)
        if hasattr(self, "eraser_size_label") and self.eraser_size_label.winfo_exists():
            self.eraser_size_label.configure(text=f"{self.eraser_radius} px")
        try:
            self.dm.set_setting("pen_eraser_radius", self.eraser_radius)
        except Exception:
            pass
        self.sound.play_tick()
        self.close_popover()

    def set_board_mode(self, mode):
        self.board_mode = mode
        self._redraw_board_background()
        if mode != "Şeffaf Ekran" and self.current_tool == "hand":
            self.select_tool("pen", play_sound=False)
            if mode in ("Yeşil Tahta", "Siyah Tahta"):
                self.select_color("#ffffff")
            elif mode in ("Beyaz Tahta", "Kareli Tahta", "Çizgili Tahta") and self.current_color == "#ffffff":
                self.select_color("#0f172a")
        self._sync_layer_visibility()
        self.sound.play_tick()

    def _redraw_board_background(self):
        self.canvas.delete("board_bg")
        if self.board_mode == "Şeffaf Ekran":
            self.canvas.configure(bg=TRANSPARENT_KEY)
            return

        # Tahta arka planı aktifken Linux ekran görüntüsü katmanını temizle ki tahtanın üstünü örtmesin
        self.canvas.delete("linux_screen_bg")
        self._linux_bg_photo = None

        sw = self._get_screen_width()
        sh = self.winfo_screenheight()
        scale = self._get_scaling()

        bg_map = {
            "Beyaz Tahta": "#f8fafc",
            "Yeşil Tahta": "#0f3822",
            "Siyah Tahta": "#0f172a",
            "Kareli Tahta": "#f8fafc",
            "Çizgili Tahta": "#fefce8",
        }
        bg_col = bg_map.get(self.board_mode, "#f8fafc")
        self.canvas.configure(bg=bg_col)
        self.canvas.create_rectangle(0, 0, sw, sh, fill=bg_col, outline=bg_col, tags=("board_bg",))

        if self.board_mode == "Kareli Tahta":
            step = max(20, int(round(32 * scale)))
            for x in range(0, sw, step):
                self.canvas.create_line(x, 0, x, sh, fill="#cbd5e1", width=1, tags=("board_bg",))
            for y in range(0, sh, step):
                self.canvas.create_line(0, y, sw, y, fill="#cbd5e1", width=1, tags=("board_bg",))
        elif self.board_mode == "Çizgili Tahta":
            step = max(24, int(round(36 * scale)))
            margin_x = int(round(90 * scale))
            self.canvas.create_line(margin_x, 0, margin_x, sh, fill="#fca5a5", width=2, tags=("board_bg",))
            for y in range(int(round(60 * scale)), sh, step):
                self.canvas.create_line(0, y, sw, y, fill="#93c5fd", width=1, tags=("board_bg",))

        if self.canvas.find_withtag("stroke"):
            self.canvas.tag_lower("board_bg", "stroke")
        if self.canvas.find_withtag("curtain_layer"):
            self.canvas.tag_raise("curtain_layer")

    def toggle_curtain(self):
        self.curtain_active = not self.curtain_active
        self._redraw_curtain()
        self._refresh_button_Highlights()
        self._sync_layer_visibility()
        if self._active_text_entry is not None:
            self._sync_active_text_preview()
        self.sound.play_tick()

    def _redraw_curtain(self):
        self.canvas.delete("curtain_layer")
        if not self.curtain_active:
            return
        sw = self._get_screen_width()
        sh = self.winfo_screenheight()
        scale = self._get_scaling()
        cy = max(int(60 * scale), min(sh - int(40 * scale), self.curtain_y))
        # Perde: koyu mürekkep tonunda düz yüzey, üstünde kâğıt renginde tutma hapı
        self.canvas.create_rectangle(0, cy, sw, sh, fill="#1F2A37", outline="#1F2A37", width=1,
                                     tags=("curtain_layer",))
        hw = int(round(74 * scale))
        hh = int(round(18 * scale))
        self.canvas.create_rectangle(
            sw // 2 - hw + hh, cy - hh, sw // 2 + hw - hh, cy + hh,
            fill="#FBF7EF", outline="#FBF7EF", tags=("curtain_layer",)
        )
        for sx in (sw // 2 - hw + hh, sw // 2 + hw - hh):
            self.canvas.create_oval(sx - hh, cy - hh, sx + hh, cy + hh, fill="#FBF7EF", outline="#FBF7EF",
                                    tags=("curtain_layer",))
        family, weight = resolve_family("bold", current_family(), sys.platform)
        self.canvas.create_text(
            sw // 2, cy, text="Perdeyi sürükle", fill="#1F2A37", font=(family, -self._px_font(13), weight),
            tags=("curtain_layer",)
        )

    # =========================================================================
    # ÇİZİM, ŞEKİL, METİN, LAZER VE GERÇEK BÖLGESEL SİLGİ İŞLEMLERİ
    # =========================================================================
    def _is_point_on_hud(self, x_root, y_root):
        try:
            for win in (self, getattr(self, "popover", None)):
                if win and win.winfo_exists() and win.state() != "withdrawn":
                    wx, wy = win.winfo_rootx(), win.winfo_rooty()
                    ww, wh = win.winfo_width(), win.winfo_height()
                    if wx <= x_root <= wx + ww and wy <= y_root <= wy + wh:
                        return True
        except Exception:
            pass
        return False

    def _on_input_hover(self, event):
        if self.current_tool == "eraser":
            self._update_eraser_cursor(event.x, event.y)
        else:
            self._clear_eraser_cursor()

    def _update_eraser_cursor(self, x, y):
        r = self.eraser_radius
        if self._eraser_cursor_id is None:
            self._eraser_cursor_id = self.canvas.create_oval(
                x - r, y - r, x + r, y + r,
                outline="#ef4444", width=2, fill="", tags=("ui_helper",)
            )
        else:
            self.canvas.coords(self._eraser_cursor_id, x - r, y - r, x + r, y + r)
            self.canvas.tag_raise(self._eraser_cursor_id)

    def _invalidate_draw_bboxes(self, bboxes):
        if sys.platform != "win32" or not user32 or not bboxes:
            return
        try:
            from ctypes import wintypes
            pad = max(16, int(self.current_width * 2) + 10)
            hwnd_canvas = self.canvas.winfo_id()
            hwnd_win = user32.GetAncestor(self.draw_win.winfo_id(), 2) or self.draw_win.winfo_id()
            for bbox in bboxes:
                if not bbox or len(bbox) < 4:
                    continue
                rect = wintypes.RECT(
                    int(bbox[0] - pad),
                    int(bbox[1] - pad),
                    int(bbox[2] + pad),
                    int(bbox[3] + pad),
                )
                user32.InvalidateRect(hwnd_canvas, ctypes.byref(rect), True)
                user32.InvalidateRect(hwnd_win, ctypes.byref(rect), True)
        except Exception:
            pass

    def _clear_shape_previews(self):
        old_bboxes = []
        for pid in list(self._shape_preview_ids):
            try:
                bb = self.canvas.bbox(pid)
                if bb:
                    old_bboxes.append(bb)
            except Exception:
                pass
        self.canvas.delete("preview")
        self._shape_preview_ids = []
        if old_bboxes:
            self._invalidate_draw_bboxes(old_bboxes)

    def _clear_eraser_cursor(self):
        if self._eraser_cursor_id is not None:
            try:
                bb = self.canvas.bbox(self._eraser_cursor_id)
                self.canvas.delete(self._eraser_cursor_id)
                if bb:
                    self._invalidate_draw_bboxes([bb])
            except Exception:
                pass
            self._eraser_cursor_id = None

    def _register_canvas_item(self, itype: str, coords: list, opts: dict) -> int:
        creators = {
            "line": self.canvas.create_line,
            "oval": self.canvas.create_oval,
            "rectangle": self.canvas.create_rectangle,
            "polygon": self.canvas.create_polygon,
            "text": self.canvas.create_text,
        }
        fn = creators[itype]
        clean_opts = {k: v for k, v in opts.items() if v != "" and v is not None}
        item_id = fn(*coords, tags=("stroke",), **clean_opts)
        self.item_specs[item_id] = (itype, list(coords), dict(clean_opts))
        return item_id

    def _add_subdivided_line(self, x1, y1, x2, y2, opts: dict, step_px: float = 9.0) -> list:
        dx = x2 - x1
        dy = y2 - y1
        dist = math.hypot(dx, dy)
        if dist <= step_px:
            return [self._register_canvas_item("line", [x1, y1, x2, y2], opts)]

        steps = max(1, int(math.ceil(dist / step_px)))
        created = []
        px, py = x1, y1
        for i in range(1, steps + 1):
            t = i / steps
            nx = x1 + dx * t
            ny = y1 + dy * t
            created.append(self._register_canvas_item("line", [px, py, nx, ny], opts))
            px, py = nx, ny
        return created

    def _on_input_down(self, event):
        if self._is_point_on_hud(event.x_root, event.y_root):
            self._ensure_topmost_lock()
            return

        # Ekrana dokunulduğu anda açık olan yan pencereyi otomatik kapat
        if self._active_popover_name:
            self.close_popover()

        if self.curtain_active and abs(event.y - self.curtain_y) <= 28:
            self._dragging_curtain = True
            return
        self._dragging_curtain = False

        if self.current_tool == "hand":
            return

        if self.current_tool == "text":
            if self._active_text_entry is not None:
                self._commit_active_text()
            else:
                self._spawn_text_input(event.x, event.y)
            return

        self._commit_active_text()
        self._start_x = event.x
        self._start_y = event.y
        self._last_x = event.x
        self._last_y = event.y
        self.current_stroke_ids = []
        self._current_erased_specs = []

        if self.current_tool == "eraser":
            self._update_eraser_cursor(event.x, event.y)
            self._erase_along(event.x, event.y, event.x, event.y)
            return

        if self.current_tool in ("pen", "highlighter", "marker"):
            w = self._effective_stroke_width()
            r = max(1.5, w / 2.0)
            opts = {"fill": self.current_color, "outline": self.current_color}
            if self.current_tool == "highlighter":
                opts["stipple"] = "gray50"
            dot_id = self._register_canvas_item("oval", [event.x - r, event.y - r, event.x + r, event.y + r], opts)
            self.current_stroke_ids.append(dot_id)

    def _on_input_drag(self, event):
        if getattr(self, "_dragging_curtain", False):
            self.curtain_y = event.y
            self._redraw_curtain()
            return

        if self.current_tool == "hand":
            return

        if self.current_tool == "eraser":
            self._update_eraser_cursor(event.x, event.y)
            lx = self._last_x if self._last_x is not None else event.x
            ly = self._last_y if self._last_y is not None else event.y
            self._erase_along(lx, ly, event.x, event.y)
            self._last_x, self._last_y = event.x, event.y
            return

        if self.current_tool == "laser":
            if self._last_x is not None and self._last_y is not None:
                glow = self.canvas.create_line(
                    self._last_x, self._last_y, event.x, event.y,
                    fill="#ef4444", width=6, capstyle="round", smooth=True, tags=("laser",)
                )
                core = self.canvas.create_line(
                    self._last_x, self._last_y, event.x, event.y,
                    fill="#fef08a", width=2, capstyle="round", smooth=True, tags=("laser",)
                )
                self.after(900, lambda g=glow, c=core: (self.canvas.delete(g), self.canvas.delete(c)))
            self._last_x, self._last_y = event.x, event.y
            return

        if self.current_tool in ("pen", "highlighter", "marker"):
            if self._last_x is not None and self._last_y is not None:
                w = self._effective_stroke_width()
                # Çok kısa hareketleri birleştir: uzun derslerde tuval öğe sayısı (ve silgi/geri al yükü) azalır
                if math.hypot(event.x - self._last_x, event.y - self._last_y) < max(3.5, w * 0.6):
                    return
                cap = "projecting" if self.current_tool == "marker" else "round"
                opts = {
                    "fill": self.current_color,
                    "width": w,
                    "capstyle": cap,
                    "joinstyle": "round",
                }
                if self.current_tool == "highlighter":
                    opts["stipple"] = "gray50"
                new_ids = self._add_subdivided_line(
                    self._last_x, self._last_y, event.x, event.y, opts, step_px=max(12.0, w * 1.5)
                )
                self.current_stroke_ids.extend(new_ids)
            self._last_x, self._last_y = event.x, event.y
            return

        if self.current_tool in ("line", "arrow", "rect", "oval", "triangle"):
            if self._start_x is None or self._start_y is None:
                return
            self._clear_shape_previews()
            self._shape_preview_ids = self._create_preview_shape(self._start_x, self._start_y, event.x, event.y)
            try:
                self.canvas.update_idletasks()
            except Exception:
                pass

    def _on_input_up(self, event):
        if getattr(self, "_dragging_curtain", False):
            self._dragging_curtain = False
            return

        if self.current_tool in ("line", "arrow", "rect", "oval", "triangle") and self._start_x is not None:
            self._clear_shape_previews()
            if math.hypot(event.x - self._start_x, event.y - self._start_y) >= 3:
                created_ids = self._commit_segmented_shape(self._start_x, self._start_y, event.x, event.y)
                self.current_stroke_ids.extend(created_ids)

        if self.current_stroke_ids:
            specs = [self.item_specs[iid] for iid in self.current_stroke_ids if iid in self.item_specs]
            if specs:
                self.undo_stack.append(("draw", specs))
                self.redo_stack.clear()
            self.current_stroke_ids = []
            if self.curtain_active:
                self.canvas.tag_raise("curtain_layer")

        if self._current_erased_specs:
            self.undo_stack.append(("erase", list(self._current_erased_specs)))
            self.redo_stack.clear()
            self._current_erased_specs = []
            self._sync_layer_visibility()

        self._start_x = None
        self._start_y = None
        self._last_x = None
        self._last_y = None
        self._ensure_topmost_lock()

    def _effective_stroke_width(self):
        if self.current_tool == "highlighter":
            return self.current_width * 3.2
        if self.current_tool == "marker":
            return self.current_width * 1.8
        return self.current_width

    def _create_preview_shape(self, x1, y1, x2, y2) -> list:
        w = self.current_width
        col = self.current_color
        nx1, ny1, nx2, ny2 = min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)
        if self.current_tool == "line":
            return [self.canvas.create_line(x1, y1, x2, y2, fill=col, width=w, capstyle="round", tags=("preview",))]
        if self.current_tool == "arrow":
            return [self.canvas.create_line(
                x1, y1, x2, y2, fill=col, width=w, capstyle="round",
                arrow=tk.LAST, arrowshape=(14, 16, 6), tags=("preview",),
            )]
        if self.current_tool == "rect":
            # 4 ayrı yuvarlatılmış çizgi ile çizim: GDI create_rectangle kalın köşe taşması/iz bırakma hatasını önler
            return [
                self.canvas.create_line(nx1, ny1, nx2, ny1, fill=col, width=w, capstyle="round", tags=("preview",)),
                self.canvas.create_line(nx2, ny1, nx2, ny2, fill=col, width=w, capstyle="round", tags=("preview",)),
                self.canvas.create_line(nx2, ny2, nx1, ny2, fill=col, width=w, capstyle="round", tags=("preview",)),
                self.canvas.create_line(nx1, ny2, nx1, ny1, fill=col, width=w, capstyle="round", tags=("preview",)),
            ]
        if self.current_tool == "oval":
            return [self.canvas.create_oval(nx1, ny1, nx2, ny2, outline=col, width=w, tags=("preview",))]
        if self.current_tool == "triangle":
            mx = (x1 + x2) / 2.0
            return [
                self.canvas.create_line(mx, y1, x1, y2, fill=col, width=w, capstyle="round", tags=("preview",)),
                self.canvas.create_line(x1, y2, x2, y2, fill=col, width=w, capstyle="round", tags=("preview",)),
                self.canvas.create_line(x2, y2, mx, y1, fill=col, width=w, capstyle="round", tags=("preview",)),
            ]
        return []

    def _commit_segmented_shape(self, x1, y1, x2, y2) -> list:
        w = self.current_width
        col = self.current_color
        opts = {"fill": col, "width": w, "capstyle": "round", "joinstyle": "round"}
        ids = []

        if self.current_tool == "line":
            ids.extend(self._add_subdivided_line(x1, y1, x2, y2, opts))
        elif self.current_tool == "arrow":
            ids.extend(self._add_subdivided_line(x1, y1, x2, y2, opts))
            angle = math.atan2(y2 - y1, x2 - x1)
            head_len = max(14.0, w * 2.6)
            for delta in (2.6, -2.6):
                hx = x2 + head_len * math.cos(angle + delta)
                hy = y2 + head_len * math.sin(angle + delta)
                ids.extend(self._add_subdivided_line(x2, y2, hx, hy, opts))
        elif self.current_tool == "rect":
            ids.extend(self._add_subdivided_line(x1, y1, x2, y1, opts))
            ids.extend(self._add_subdivided_line(x2, y1, x2, y2, opts))
            ids.extend(self._add_subdivided_line(x2, y2, x1, y2, opts))
            ids.extend(self._add_subdivided_line(x1, y2, x1, y1, opts))
        elif self.current_tool == "triangle":
            mx = (x1 + x2) / 2.0
            ids.extend(self._add_subdivided_line(mx, y1, x1, y2, opts))
            ids.extend(self._add_subdivided_line(x1, y2, x2, y2, opts))
            ids.extend(self._add_subdivided_line(x2, y2, mx, y1, opts))
        elif self.current_tool == "oval":
            cx = (x1 + x2) / 2.0
            cy = (y1 + y2) / 2.0
            rx = abs(x2 - x1) / 2.0
            ry = abs(y2 - y1) / 2.0
            circum = math.pi * (1.5 * (rx + ry) - math.sqrt(max(0.0, rx * ry)))
            steps = max(36, int(circum / 4.5))
            pts = [
                (cx + rx * math.cos(2.0 * math.pi * i / steps), cy + ry * math.sin(2.0 * math.pi * i / steps))
                for i in range(steps + 1)
            ]
            for i in range(steps):
                ids.append(
                    self._register_canvas_item("line", [pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]], opts)
                )
        return ids

    def _spawn_text_input(self, x, y):
        self._commit_active_text()
        scale = self._get_scaling()
        font_sz = max(18, int(round(self.current_width * 4.2 * scale)))
        family, weight = resolve_family("bold", current_family(), sys.platform)
        font_spec = (family, -font_sz, weight)
        tk_font = tkfont.Font(family=family, size=-font_sz, weight=weight)
        line_h = max(font_sz + 4, int(tk_font.metrics("linespace")))

        target_win = self.draw_win if sys.platform != "win32" else self.input_win
        editor = tk.Text(
            target_win,
            width=1,
            height=1,
            font=tk_font,
            wrap="none",
            undo=True,
            bd=0,
            highlightthickness=0,
        )
        if sys.platform != "win32":
            editor.place(x=-24, y=-24, width=1, height=1)
        else:
            editor.place(x=0, y=0, width=1, height=1)

        box_id = self.canvas.create_rectangle(
            x - 6, y - 6, x + int(84 * scale), y + line_h + 6,
            outline="#38bdf8", dash=(4, 4), width=1.5, tags=("text_live",),
        )
        text_id = self.canvas.create_text(
            x, y, text="", fill=self.current_color, anchor="nw", justify="left",
            font=font_spec, tags=("text_live",),
        )
        caret_id = self.canvas.create_line(
            x, y + 2, x, y + line_h - 2,
            fill=self.current_color, width=max(2, int(font_sz * 0.08)), tags=("text_live",),
        )

        self._active_text_entry = {
            "editor": editor,
            "x": x,
            "y": y,
            "font_sz": font_sz,
            "font_spec": font_spec,
            "tk_font": tk_font,
            "line_h": line_h,
            "scale": scale,
            "box_id": box_id,
            "text_id": text_id,
            "caret_id": caret_id,
            "caret_on": True,
        }

        def _schedule_sync(_e=None):
            self.after_idle(self._sync_active_text_preview)

        editor.bind("<Key>", _schedule_sync)
        editor.bind("<KeyRelease>", _schedule_sync)
        editor.bind("<ButtonRelease-1>", _schedule_sync)
        editor.bind("<<Paste>>", _schedule_sync)
        editor.bind("<Escape>", lambda _e: (self._cancel_active_text(), "break")[1])

        try:
            target_win.lift()
            editor.focus_force()
            self.after(20, lambda: editor.winfo_exists() and editor.focus_force())
        except Exception:
            editor.focus_set()

        self._sync_active_text_preview()
        self._schedule_text_caret_blink()

    def _collect_live_text_bboxes(self, st: dict) -> list:
        bboxes = []
        for k in ("box_id", "text_id", "caret_id"):
            iid = st.get(k)
            if iid:
                try:
                    bb = self.canvas.bbox(iid)
                    if bb:
                        bboxes.append(bb)
                except Exception:
                    pass
        return bboxes

    def _sync_active_text_preview(self):
        st = self._active_text_entry
        if not st:
            return
        editor = st["editor"]
        if not editor.winfo_exists():
            return

        old_bboxes = self._collect_live_text_bboxes(st)
        raw = editor.get("1.0", "end-1c")
        x, y = st["x"], st["y"]
        tk_font = st["tk_font"]
        line_h = st["line_h"]

        self.canvas.itemconfigure(st["text_id"], text=raw, fill=self.current_color)

        lines = raw.split("\n")
        try:
            ins = editor.index("insert")
            li_s, ci_s = ins.split(".")
            li, ci = max(1, int(li_s)), max(0, int(ci_s))
        except Exception:
            li, ci = len(lines), len(lines[-1]) if lines else 0

        cur_line_txt = lines[li - 1][:ci] if 1 <= li <= len(lines) else ""
        cx = x + tk_font.measure(cur_line_txt)
        cy1 = y + (li - 1) * line_h + 2
        cy2 = cy1 + line_h - 4
        st["caret_on"] = True
        self.canvas.coords(st["caret_id"], cx, cy1, cx, cy2)
        self.canvas.itemconfigure(st["caret_id"], fill=self.current_color, state="normal")

        max_w = max([tk_font.measure(ln) for ln in lines] + [int(80 * st["scale"])])
        tot_h = max(line_h, len(lines) * line_h)
        pad = 6
        self.canvas.coords(st["box_id"], x - pad, y - pad, x + max_w + pad + 6, y + tot_h + pad)
        self.canvas.tag_raise("text_live")

        if old_bboxes:
            self._invalidate_draw_bboxes(old_bboxes)

    def _schedule_text_caret_blink(self):
        if self._text_blink_id is not None:
            try:
                self.after_cancel(self._text_blink_id)
            except Exception:
                pass
            self._text_blink_id = None
        if not self._active_text_entry:
            return

        def _toggle():
            self._text_blink_id = None
            st = self._active_text_entry
            if not st:
                return
            st["caret_on"] = not st["caret_on"]
            old_bb = []
            try:
                bb = self.canvas.bbox(st["caret_id"])
                if bb:
                    old_bb.append(bb)
                self.canvas.itemconfigure(
                    st["caret_id"],
                    state="normal" if st["caret_on"] else "hidden",
                )
            except Exception:
                return
            if not st["caret_on"] and old_bb:
                self._invalidate_draw_bboxes(old_bb)
            self._text_blink_id = self.after(480, _toggle)

        self._text_blink_id = self.after(480, _toggle)

    def _cleanup_live_text(self, st: dict):
        if self._text_blink_id is not None:
            try:
                self.after_cancel(self._text_blink_id)
            except Exception:
                pass
            self._text_blink_id = None

        old_bboxes = self._collect_live_text_bboxes(st)
        try:
            self.canvas.delete("text_live")
        except Exception:
            pass
        if old_bboxes:
            self._invalidate_draw_bboxes(old_bboxes)
        try:
            if st["editor"].winfo_exists():
                st["editor"].destroy()
        except Exception:
            pass

    def _commit_active_text(self):
        if not self._active_text_entry:
            return
        st = self._active_text_entry
        self._active_text_entry = None
        try:
            txt = st["editor"].get("1.0", "end-1c").rstrip("\n")
            x, y, font_spec = st["x"], st["y"], st["font_spec"]
            self._cleanup_live_text(st)
            if txt.strip():
                opts = {
                    "text": txt,
                    "fill": self.current_color,
                    "anchor": "nw",
                    "justify": "left",
                    "font": font_spec,
                }
                item_id = self._register_canvas_item("text", [x, y], opts)
                self.undo_stack.append(("draw", [self.item_specs[item_id]]))
                self.redo_stack.clear()
                self.sound.play_tick()
        except Exception:
            self._cleanup_live_text(st)

    def _cancel_active_text(self):
        if not self._active_text_entry:
            return
        st = self._active_text_entry
        self._active_text_entry = None
        self._cleanup_live_text(st)

    @staticmethod
    def _point_to_segment_dist(px, py, x1, y1, x2, y2) -> float:
        dx = x2 - x1
        dy = y2 - y1
        if dx == 0 and dy == 0:
            return math.hypot(px - x1, py - y1)
        t = ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)
        t = max(0.0, min(1.0, t))
        return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))

    def _erase_along(self, x1, y1, x2, y2):
        r = float(self.eraser_radius)
        dist = math.hypot(x2 - x1, y2 - y1)
        steps = max(1, int(math.ceil(dist / max(3.0, r * 0.35))))
        for i in range(steps + 1):
            t = i / steps
            cx = x1 + (x2 - x1) * t
            cy = y1 + (y2 - y1) * t
            self._erase_circle_at(cx, cy, r)

    def _erase_circle_at(self, cx: float, cy: float, r: float):
        candidates = self.canvas.find_overlapping(cx - r, cy - r, cx + r, cy + r)
        for item_id in candidates:
            if item_id not in self.item_specs:
                continue
            itype, coords, opts = self.item_specs[item_id]
            hit = False
            if itype == "line" and len(coords) >= 4:
                d = self._point_to_segment_dist(cx, cy, coords[0], coords[1], coords[2], coords[3])
                stroke_half = float(opts.get("width", 2.0)) * 0.5
                hit = d <= (r + stroke_half)
            elif itype == "oval" and len(coords) >= 4:
                ox = (coords[0] + coords[2]) * 0.5
                oy = (coords[1] + coords[3]) * 0.5
                orad = abs(coords[2] - coords[0]) * 0.5
                hit = math.hypot(cx - ox, cy - oy) <= (r + orad)
            else:
                bbox = self.canvas.bbox(item_id)
                if bbox:
                    bx = max(bbox[0], min(cx, bbox[2]))
                    by = max(bbox[1], min(cy, bbox[3]))
                    hit = math.hypot(cx - bx, cy - by) <= r

            if hit:
                self._current_erased_specs.append((itype, coords, opts))
                del self.item_specs[item_id]
                self.canvas.delete(item_id)

    # =========================================================================
    # GERİ AL / İLERİ AL / TEMİZLE / EKRAN GÖRÜNTÜSÜ
    # =========================================================================
    def _delete_matching_specs(self, target_specs: list):
        target_set = {(itype, tuple(coords)) for itype, coords, _ in target_specs}
        to_remove = [
            iid for iid, (itype, coords, _) in self.item_specs.items()
            if (itype, tuple(coords)) in target_set
        ]
        for iid in to_remove:
            del self.item_specs[iid]
            self.canvas.delete(iid)

    def _restore_specs(self, specs: list):
        for itype, coords, opts in specs:
            self._register_canvas_item(itype, coords, opts)
        if self.curtain_active:
            self.canvas.tag_raise("curtain_layer")

    def undo_last(self):
        self._commit_active_text()
        if not self.undo_stack:
            return
        action, specs = self.undo_stack.pop()
        if action == "draw":
            self._delete_matching_specs(specs)
        elif action == "erase":
            self._restore_specs(specs)
        self.redo_stack.append((action, specs))
        self.sound.play_tick()
        self._sync_layer_visibility()

    def redo_last(self):
        if not self.redo_stack:
            return
        action, specs = self.redo_stack.pop()
        if action == "draw":
            self._restore_specs(specs)
        elif action == "erase":
            self._delete_matching_specs(specs)
        self.undo_stack.append((action, specs))
        self.sound.play_tick()
        self._sync_layer_visibility()

    def clear_all(self):
        self._commit_active_text()
        self.close_popover()
        if self.item_specs:
            all_specs = list(self.item_specs.values())
            self.undo_stack.append(("erase", all_specs))
            self.redo_stack.clear()
        self.canvas.delete("stroke")
        self.canvas.delete("laser")
        self.item_specs.clear()
        self.current_stroke_ids.clear()
        self.sound.play_tick()
        self._sync_layer_visibility()

    def _capture_screen_png_bytes(self) -> bytes:
        try:
            import io
            from PIL import ImageGrab
            img = ImageGrab.grab()
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            return buf.getvalue()
        except Exception:
            pass

        if sys.platform.startswith("win"):
            import struct
            import zlib
            from ctypes import wintypes

            u32 = ctypes.windll.user32
            gdi32 = ctypes.windll.gdi32
            w = u32.GetSystemMetrics(0)
            h = u32.GetSystemMetrics(1)

            hdc_screen = u32.GetDC(0)
            hdc_mem = gdi32.CreateCompatibleDC(hdc_screen)
            hbmp = gdi32.CreateCompatibleBitmap(hdc_screen, w, h)
            old_obj = gdi32.SelectObject(hdc_mem, hbmp)
            gdi32.BitBlt(hdc_mem, 0, 0, w, h, hdc_screen, 0, 0, 0x00CC0020)

            class BITMAPINFOHEADER(ctypes.Structure):
                _fields_ = [
                    ("biSize", wintypes.DWORD),
                    ("biWidth", wintypes.LONG),
                    ("biHeight", wintypes.LONG),
                    ("biPlanes", wintypes.WORD),
                    ("biBitCount", wintypes.WORD),
                    ("biCompression", wintypes.DWORD),
                    ("biSizeImage", wintypes.DWORD),
                    ("biXPelsPerMeter", wintypes.LONG),
                    ("biYPelsPerMeter", wintypes.LONG),
                    ("biClrUsed", wintypes.DWORD),
                    ("biClrImportant", wintypes.DWORD),
                ]

            bmi = BITMAPINFOHEADER()
            bmi.biSize = ctypes.sizeof(BITMAPINFOHEADER)
            bmi.biWidth = w
            bmi.biHeight = -h
            bmi.biPlanes = 1
            bmi.biBitCount = 32
            bmi.biCompression = 0

            buf_len = w * h * 4
            raw = ctypes.create_string_buffer(buf_len)
            gdi32.GetDIBits(hdc_mem, hbmp, 0, h, raw, ctypes.byref(bmi), 0)

            gdi32.SelectObject(hdc_mem, old_obj)
            gdi32.DeleteObject(hbmp)
            gdi32.DeleteDC(hdc_mem)
            u32.ReleaseDC(0, hdc_screen)

            bgra = raw.raw
            rows = []
            stride = w * 4
            for y in range(h):
                row_bgra = bgra[y * stride : (y + 1) * stride]
                row_rgb = bytearray(w * 3 + 1)
                row_rgb[0] = 0
                row_rgb[1::3] = row_bgra[2::4]
                row_rgb[2::3] = row_bgra[1::4]
                row_rgb[3::3] = row_bgra[0::4]
                rows.append(bytes(row_rgb))

            def png_chunk(chunk_type: bytes, data: bytes) -> bytes:
                crc = zlib.crc32(chunk_type + data) & 0xFFFFFFFF
                return struct.pack("!I", len(data)) + chunk_type + data + struct.pack("!I", crc)

            ihdr = struct.pack("!IIBBBBB", w, h, 8, 2, 0, 0, 0)
            idat = zlib.compress(b"".join(rows), 6)
            return b"\x89PNG\r\n\x1a\n" + png_chunk(b"IHDR", ihdr) + png_chunk(b"IDAT", idat) + png_chunk(b"IEND", b"")

        raise RuntimeError("Ekran yakalama modülü bulunamadı.")

    def save_screenshot(self):
        """Ekranın (çizimlerle birlikte) görüntüsünü PNG olarak kaydeder. Kaydedildiyse True döner."""
        try:
            self.close_popover()
            self.withdraw()
            self.update()
            png_bytes = self._capture_screen_png_bytes()
        except Exception as e:
            self.deiconify()
            self._run_dialog(messagebox.showwarning, "Ekran görüntüsü alınamadı", str(e))
            return False
        self.deiconify()

        desktop = os.path.join(os.path.expanduser("~"), "Desktop")
        default_name = f"Novaboard_Tahta_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        save_path = self._run_dialog(
            filedialog.asksaveasfilename,
            title="Ekran görüntüsünü kaydet",
            initialdir=desktop if os.path.exists(desktop) else os.path.expanduser("~"),
            initialfile=default_name,
            defaultextension=".png",
            filetypes=[("PNG Görseli", "*.png")],
        )
        if not save_path:
            return False
        try:
            with open(save_path, "wb") as f:
                f.write(png_bytes)
        except Exception as e:
            self._run_dialog(messagebox.showwarning, "Kaydedilemedi", str(e))
            return False
        self._run_dialog(messagebox.showinfo, "Kaydedildi", f"Ekran görüntüsü kaydedildi:\n{save_path}")
        return True

    # =========================================================================
    # TEMA VE VURGU GÜNCELLEMESİ
    # =========================================================================
    def _refresh_button_Highlights(self):
        t = self.tm.get_theme()
        shape_selected = self.current_tool in (*SHAPE_TOOLS, "marker")

        # Seçili araç: mercan zemin + beyaz simge. Diğerleri zeminsiz, üzerine gelince açık ton.
        for tid, btn in getattr(self, "tool_buttons", {}).items():
            is_sel = (tid == self.current_tool) or (tid == "shapes" and shape_selected)
            btn.configure(
                image=self.icons_sel[tid] if is_sel else self.icons[tid],
                fg_color=t["action"] if is_sel else "transparent",
                hover_color=t["action_hover"] if is_sel else t["bg_hover"],
            )

        # Açılır panel düğmeleri ve tahta modu: açık zeminle belirtilir
        if hasattr(self, "palette_btn"):
            is_pal = self._active_popover_name == "palette"
            self.palette_btn.configure(fg_color=t["bg_hover"] if is_pal else "transparent", hover_color=t["bg_hover"])

        if hasattr(self, "board_btn"):
            is_brd = self._active_popover_name == "board" or self.board_mode != "Şeffaf Ekran" or self.curtain_active
            self.board_btn.configure(fg_color=t["bg_hover"] if is_brd else "transparent", hover_color=t["bg_hover"])

        for b in (getattr(self, "undo_btn", None), getattr(self, "redo_btn", None), getattr(self, "shot_btn", None)):
            if b is not None:
                b.configure(fg_color="transparent", hover_color=t["bg_hover"])
        if hasattr(self, "clear_btn"):
            self.clear_btn.configure(fg_color="transparent", hover_color=t["danger_bg"])

        for lbl, btn in getattr(self, "width_buttons", {}).items():
            if btn.winfo_exists():
                is_sel = lbl == self.thickness_label
                btn.configure(
                    fg_color=t["accent"] if is_sel else t["bg_card"],
                    hover_color=t["accent_hover"] if is_sel else t["bg_hover"],
                    text_color=t["accent_text"] if is_sel else t["text_primary"],
                    border_color=t["accent"] if is_sel else t["border"],
                    font=font(13, bold=is_sel),
                )

    def apply_theme(self):
        try:
            super().apply_theme()
            if getattr(self, "_icon_ink", None) != self.tm.get_theme()["text_primary"]:
                self._build_icons()
                if hasattr(self, "palette_btn"):
                    self.palette_btn.configure(image=self.icons["palette"])
                    self.board_btn.configure(image=self.icons["board"])
                    self.undo_btn.configure(image=self.icons["undo"])
                    self.redo_btn.configure(image=self.icons["redo"])
                    self.shot_btn.configure(image=self.icons["camera"])
                    self.clear_btn.configure(image=self.icons["trash"])
            if hasattr(self, "drag_grip"):
                self._draw_bar_grip()
            self._restyle_tooltip()
            self._refresh_button_Highlights()
        except Exception:
            pass

    def destroy(self):
        try:
            self.reset_and_clear()
        except Exception:
            pass
        try:
            self.tm.unregister_callback(self.apply_theme)
        except Exception:
            pass
        for win in (
            getattr(self, "draw_win", None),
            getattr(self, "input_win", None),
            getattr(self, "popover", None),
            getattr(self, "tooltip_win", None),
        ):
            try:
                if win and win.winfo_exists():
                    win.destroy()
            except Exception:
                pass
        super().destroy()
