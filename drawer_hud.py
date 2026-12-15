import sys
import ctypes
import random
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk

from notebook_overlay import NotebookRevealOverlay, TrashResetOverlay
from theme_manager import log_exception
from ui_kit import (
    ThemedMixin, font, set_window_icon, run_modal, modal_open, button, ellipsize, resolve,
    BTN_PRIMARY, BTN_QUIET, OPTION_MENU, RADIUS_BUTTON, RADIUS_CARD,
    TEXT_PRIMARY, TEXT_SECONDARY,
)


class DrawerHUD(ThemedMixin, ctk.CTkToplevel):
    """
    Novaboard - akıllı tahtada öğrenci seçme çekmecesi.
    Ekranın sağ üst köşesine sabitlenir. Soldaki tutamaçtaki oka (›) basınca ekranın
    sağ kenarına doğru kayar ve yalnızca tutamaç (‹) kalır.
    Tekrar tıklandığında yumuşak animasyonla sola doğru geri açılarak kura paneli sunulur.
    Öğrenci seçildiğinde tam ekran kareli defter animasyonunu başlatır.
    """

    def __init__(self, master, data_manager, sound_player, theme_manager, on_return_to_main, on_toggle_pen=None):
        super().__init__(master)
        self.dm = data_manager
        self.sound = sound_player
        self.tm = theme_manager
        self.on_return_to_main = on_return_to_main
        self.on_toggle_pen = on_toggle_pen

        self.overrideredirect(True)
        set_window_icon(self, default=False)

        self.full_width = 380
        self.collapsed_width = 44
        self.panel_height = 176
        self.margin_right = 10

        self._is_collapsed = False
        self._is_animating_slide = False
        self._is_picking = False
        self._last_shown_student = None
        self._is_cycle_completed = False

        self._is_dragging = False
        self._drag_start_x = 0
        self._drag_start_y = 0
        self._win_orig_x = 0
        self._win_orig_y = 0
        self._custom_pos_set = False
        self.pos_x = 0
        self.pos_y = 20
        self._load_or_compute_position(self.full_width)

        self.attributes("-topmost", True)
        self.lift()
        self.geometry(f"{self.full_width}x{self.panel_height}+{self.pos_x}+{self.pos_y}")

        self._setup_ui()
        self._bind_events()
        self.refresh_display()
        self.apply_theme()
        self.tm.register_callback(self.apply_theme)
        self.after(50, self._ensure_topmost_lock)
        self._start_topmost_watchdog()

    def _force_win32_topmost(self):
        if sys.platform == "win32":
            try:
                user32 = ctypes.windll.user32
                hwnd = user32.GetAncestor(self.winfo_id(), 2)
                if not hwnd:
                    hwnd = self.winfo_id()
                # HWND_TOPMOST = -1, SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE | SWP_SHOWWINDOW = 0x0053
                user32.SetWindowPos(hwnd, ctypes.c_void_p(-1), 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0010)  # HWND_TOPMOST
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

    def _dialog(self, fn, *args, **kwargs):
        """messagebox çağrılarını çekmecenin üstünde ve bekçiler askıdayken gösterir."""
        kwargs.setdefault("parent", self)
        return run_modal(fn, *args, **kwargs)

    def _is_already_on_top_win32(self):
        """Çekmece zaten en üstteyse (üstünde görünür pencere yoksa) tekrar öne çekmeye gerek yok."""
        try:
            user32 = ctypes.windll.user32
            hwnd = user32.GetAncestor(self.winfo_id(), 2) or self.winfo_id()
            if not (user32.GetWindowLongW(hwnd, -20) & 0x00000008):  # WS_EX_TOPMOST
                return False
            h = user32.GetWindow(hwnd, 3)  # GW_HWNDPREV
            while h:
                if user32.IsWindowVisible(h):
                    return False
                h = user32.GetWindow(h, 3)
            return True
        except Exception:
            return False

    def _ensure_topmost_lock(self):
        if modal_open():
            return
        if sys.platform == "win32":
            # Gereksiz yeniden yığma pencereleri titretir: yalnızca gerçekten gerekiyorsa öne al
            try:
                if self.state() != "withdrawn" and not self._is_already_on_top_win32():
                    self._force_win32_topmost()
            except Exception:
                pass
            return
        try:
            if self.state() != "withdrawn":
                self.attributes("-topmost", True)
                self.lift()
                self._force_win32_topmost()
        except Exception:
            pass

    # =========================================================================
    # ARAYÜZ KURULUMU
    # =========================================================================
    def _px(self, dp):
        """Canvas boyutları CTk ölçeğiyle büyümez; elle ölçeklenir."""
        return int(round(dp * self._get_scaling()))

    def _make_icon_button(self, parent, kind, command, hint, bg_key="bg_main"):
        size = self._px(34)
        cv = tk.Canvas(parent, width=size, height=size, highlightthickness=0, bd=0, cursor="hand2")
        cv._icon_kind = kind
        cv._bg_key = bg_key
        cv._hover = False
        cv.bind("<Button-1>", lambda _e: command())
        cv.bind("<Enter>", lambda _e, c=cv, h=hint: self._on_icon_hover(c, True, h))
        cv.bind("<Leave>", lambda _e, c=cv: self._on_icon_hover(c, False, None))
        self._icon_buttons.append(cv)
        self._draw_icon(cv)
        return cv

    def _on_icon_hover(self, cv, hovering, hint):
        cv._hover = hovering
        self._draw_icon(cv)
        # İpucu çekmecenin kendi alt satırında gösterilir: ayrı bir üstte-kalan pencere açmak
        # beyaz tahta açıkken üstte kalma yarışına (titreme) yol açabilir.
        t = self.tm.get_theme()
        if hovering:
            self._hint_backup = (self.sub_label.cget("text"), self.sub_label.cget("text_color"))
            self.sub_label.configure(text=hint, text_color=t["text_primary"])
        elif getattr(self, "_hint_backup", None):
            text, color = self._hint_backup
            self._hint_backup = None
            self.sub_label.configure(text=text, text_color=color)

    def _draw_icon(self, cv):
        t = self.tm.get_theme()
        s = self._px(34)
        cv.delete("all")
        bg = t[cv._bg_key]
        cv.configure(bg=bg)
        ink = t["text_primary"]
        if cv._hover:
            r = self._px(9)
            cv.create_polygon(
                r, 0, s - r, 0, s, 0, s, r, s, s - r, s, s, s - r, s, r, s, 0, s, 0, s - r, 0, r, 0, 0,
                smooth=True, fill=t["bg_hover"], outline="",
            )
        w = max(2, self._px(2))
        u = s / 34.0
        if cv._icon_kind == "pen":
            cv.create_line(11 * u, 23 * u, 22 * u, 12 * u, fill=ink, width=self._px(5), capstyle="round")
            cv.create_polygon(8 * u, 26 * u, 10 * u, 20 * u, 14 * u, 24 * u, fill=ink, outline=ink)
            cv.create_line(20 * u, 14 * u, 24 * u, 18 * u, fill=bg, width=max(1, self._px(1)))
        elif cv._icon_kind == "home":
            cv.create_line(8 * u, 17 * u, 17 * u, 9 * u, 26 * u, 17 * u, fill=ink, width=w,
                           capstyle="round", joinstyle="round")
            cv.create_line(11 * u, 15 * u, 11 * u, 25 * u, 23 * u, 25 * u, 23 * u, 15 * u, fill=ink, width=w,
                           capstyle="round", joinstyle="round")
            cv.create_line(15.5 * u, 25 * u, 15.5 * u, 20 * u, 18.5 * u, 20 * u, 18.5 * u, 25 * u, fill=ink,
                           width=max(1, self._px(1.5)))

    def _draw_handle(self):
        """Sol tutamaç: üstte taşıma noktaları, ortada açma/kapama oku."""
        t = self.tm.get_theme()
        bg = t["bg_sidebar"]
        dots = t["text_muted"]
        ink = t["text_primary"]

        g = self.collapsed_drag
        g.delete("all")
        g.configure(bg=bg)
        gw, gh = int(g.cget("width")), int(g.cget("height"))
        r = max(1, self._px(1.6))
        for col in (-1, 1):
            for row in (-1, 0, 1):
                cx = gw / 2 + col * self._px(4)
                cy = gh / 2 + row * self._px(5)
                g.create_oval(cx - r, cy - r, cx + r, cy + r, fill=dots, outline="")

        a = self.toggle_btn
        a.delete("all")
        a.configure(bg=bg)
        aw, ah = int(a.cget("width")), int(a.cget("height"))
        cx, cy = aw / 2, ah / 2
        d = self._px(6)
        # Açıkken "›" (sağa itip kapat), kapalıyken "‹" (sola çekip aç)
        if self._is_collapsed:
            pts = (cx + d / 2, cy - d, cx - d / 2, cy, cx + d / 2, cy + d)
        else:
            pts = (cx - d / 2, cy - d, cx + d / 2, cy, cx - d / 2, cy + d)
        a.create_line(*pts, fill=ink, width=max(2, self._px(2.5)), capstyle="round", joinstyle="round")

    def _setup_ui(self):
        self._icon_buttons = []
        self._hint_backup = None

        self.main_container = self.styled(
            ctk.CTkFrame(self, corner_radius=RADIUS_CARD, border_width=1), fg_color="bg_main", border_color="border"
        )
        self.main_container.pack(fill="both", expand=True)

        # 1. Sol tutamaç (taşıma noktaları + ok)
        self.handle_frame = self.styled(
            ctk.CTkFrame(self.main_container, width=self.collapsed_width - 6, corner_radius=RADIUS_BUTTON),
            fg_color="bg_sidebar",
        )
        self.handle_frame.pack(side="left", fill="y", padx=3, pady=3)
        self.handle_frame.pack_propagate(False)

        self.collapsed_drag = tk.Canvas(self.handle_frame, width=self._px(30), height=self._px(26),
                                        highlightthickness=0, bd=0, cursor="fleur")
        self.collapsed_drag.pack(side="top", pady=(self._px(6), 0))

        self.toggle_btn = tk.Canvas(self.handle_frame, width=self._px(30), height=self._px(60),
                                    highlightthickness=0, bd=0, cursor="hand2")
        self.toggle_btn.pack(expand=True)
        for w in (self.toggle_btn,):
            w.bind("<Button-1>", lambda _e: self.toggle_collapse())
        self._draw_handle()

        # 2. Sağ gövde
        self.content_panel = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.content_panel.pack(side="left", fill="both", expand=True, padx=(8, 12), pady=10)

        # Üst satır: sınıf seçici, kalan sayısı, simge butonları
        self.header_frame = ctk.CTkFrame(self.content_panel, fg_color="transparent", height=36)
        self.header_frame.pack(fill="x")
        self.header_frame.pack_propagate(False)
        self.drag_grip = self.header_frame  # sürükleme başlıktaki boş alandan yapılır

        self.class_var = ctk.StringVar(value=self.dm.get_active_class())
        class_names = self.dm.get_class_names() or ["Sınıf yok"]
        self.class_dropdown = self.styled(
            ctk.CTkOptionMenu(
                self.header_frame, values=class_names, variable=self.class_var, command=self._on_class_changed,
                width=104, height=34, corner_radius=RADIUS_BUTTON, font=font(14, bold=True),
                dropdown_font=font(14),
            ),
            OPTION_MENU,
        )
        self.class_dropdown.pack(side="left")

        self.stats_label = self.styled(
            ctk.CTkLabel(self.header_frame, text="", font=font(13, bold=True)), TEXT_SECONDARY
        )
        self.stats_label.pack(side="left", padx=(10, 0))

        self.close_btn = self._make_icon_button(self.header_frame, "home", self._go_to_main, "Ana pencere")
        self.close_btn.pack(side="right")
        self.settings_btn = self.close_btn
        self.pen_btn = self._make_icon_button(self.header_frame, "pen", self._toggle_pen, "Kalem")
        self.pen_btn.pack(side="right", padx=(0, 2))

        # Orta: öğrenci adı
        self.card_frame = ctk.CTkFrame(self.content_panel, fg_color="transparent", height=70)
        self.card_frame.pack(fill="x", pady=(4, 2))
        self.card_frame.pack_propagate(False)

        self.name_label = self.styled(
            ctk.CTkLabel(self.card_frame, text="", font=font(20, weight="extrabold"), anchor="w"), TEXT_PRIMARY
        )
        self.name_label.pack(fill="x", expand=True, pady=(4, 0))

        self.sub_label = self.styled(
            ctk.CTkLabel(self.card_frame, text="", font=font(13), anchor="w"), TEXT_SECONDARY
        )
        self.sub_label.pack(fill="x", pady=(0, 2))

        # Alt satır: ana buton + sessiz butonlar
        self.actions_frame = ctk.CTkFrame(self.content_panel, fg_color="transparent")
        self.actions_frame.pack(fill="x", side="bottom")

        self.pick_button = button(self.actions_frame, "Öğrenci seç", kind="primary", command=self.start_pick,
                                  theme_manager=self.tm, height=42)
        self.pick_button.pack(side="left", expand=True, fill="x", padx=(0, 6))

        self.undo_btn = self.styled(
            button(self.actions_frame, "Geri al", kind="quiet", width=74, height=42, font=font(14),
                   command=self._undo_last),
            BTN_QUIET,
        )
        self.undo_btn.pack(side="left")

        self.reset_btn = self.styled(
            button(self.actions_frame, "Sıfırla", kind="quiet", width=70, height=42, font=font(14),
                   command=self._confirm_manual_reset),
            BTN_QUIET,
        )
        self.reset_btn.pack(side="left")

    def _bind_events(self):
        self.bind("<FocusOut>", lambda e: self._ensure_topmost_lock())
        self.bind("<FocusIn>", lambda e: self._ensure_topmost_lock())
        self.bind("<space>", lambda e: self.start_pick())
        self.bind("<Return>", lambda e: self.start_pick())
        self.bind("<Escape>", lambda e: self._go_to_main())
        self.bind("<Control-z>", lambda e: self._undo_last())

        for w in (self.drag_grip, self.collapsed_drag, self.header_frame, self.card_frame, self.name_label, self.main_container):
            w.bind("<Button-1>", self._start_drag)
            w.bind("<B1-Motion>", self._on_drag)
            w.bind("<ButtonRelease-1>", self._end_drag)

    # =========================================================================
    # SERBEST TAŞIMA VE EKRAN KONUMU
    # =========================================================================
    def _load_or_compute_position(self, width_dp):
        scale = self._get_scaling()
        sw = self._get_screen_width()
        sh = self.winfo_screenheight()
        actual_w = int(round(width_dp * scale))
        actual_h = int(round(self.panel_height * scale))
        saved_x = self.dm.get_setting("drawer_pos_x", None)
        saved_y = self.dm.get_setting("drawer_pos_y", None)
        if saved_x is not None and saved_y is not None:
            sx, sy = int(saved_x), int(saved_y)
            if 0 <= sx <= max(0, sw - actual_w) and 0 <= sy <= max(0, sh - actual_h):
                self.pos_x = sx
                self.pos_y = sy
                self._custom_pos_set = True
                return
        self.pos_y = int(round(20 * scale))
        self.pos_x = self._get_x_for_width(width_dp)
        self._custom_pos_set = False

    def _start_drag(self, event):
        self._drag_start_x = event.x_root
        self._drag_start_y = event.y_root
        self._win_orig_x = self.winfo_x()
        self._win_orig_y = self.winfo_y()
        self._is_dragging = True

    def _on_drag(self, event):
        if not self._is_dragging:
            return
        scale = self._get_scaling()
        cur_w = self.collapsed_width if self._is_collapsed else self.full_width
        actual_w = int(round(cur_w * scale))
        actual_h = int(round(self.panel_height * scale))
        new_x = max(0, min(self._get_screen_width() - actual_w, self._win_orig_x + event.x_root - self._drag_start_x))
        new_y = max(0, min(self.winfo_screenheight() - actual_h, self._win_orig_y + event.y_root - self._drag_start_y))

        self.pos_x = new_x
        self.pos_y = new_y
        self._custom_pos_set = True
        self.geometry(f"{cur_w}x{self.panel_height}+{new_x}+{new_y}")

    def _end_drag(self, _event):
        self._is_dragging = False
        try:
            self.dm.set_setting("drawer_pos_x", self.pos_x)
            self.dm.set_setting("drawer_pos_y", self.pos_y)
        except Exception:
            pass

    def _get_screen_width(self):
        try:
            if sys.platform == "win32":
                sw = ctypes.windll.user32.GetSystemMetrics(0)
                if sw > 0:
                    return sw
        except Exception:
            pass
        return self.winfo_screenwidth()

    def _get_scaling(self):
        try:
            return ctk.ScalingTracker.get_window_scaling(self)
        except Exception:
            return 1.0

    def _get_x_for_width(self, width_dp):
        actual_px = int(round(width_dp * self._get_scaling()))
        return max(0, self._get_screen_width() - actual_px - self.margin_right)

    def deiconify(self):
        super().deiconify()
        cur_w = self.collapsed_width if self._is_collapsed else self.full_width
        if not self._custom_pos_set:
            self._load_or_compute_position(cur_w)
        self.geometry(f"{cur_w}x{self.panel_height}+{self.pos_x}+{self.pos_y}")
        self._ensure_topmost_lock()

    # =========================================================================
    # KAYAN ÇEKMECE ANİMASYONU (GİZLENME / GERİ ÇIKMA)
    # =========================================================================
    def toggle_collapse(self):
        if self._is_animating_slide:
            return

        self._is_animating_slide = True
        self._is_collapsed = not self._is_collapsed
        self.sound.play_tick()

        start_w = self.full_width if self._is_collapsed else self.collapsed_width
        target_w = self.collapsed_width if self._is_collapsed else self.full_width
        steps = 8
        cur_step = 0

        if self._is_collapsed:
            self.content_panel.pack_forget()

        scale = self._get_scaling()
        anchor_right = self.pos_x + int(round(start_w * scale))

        def _place_at_width(w):
            if not self._custom_pos_set:
                self.pos_x = self._get_x_for_width(w)
            else:
                self.pos_x = max(0, anchor_right - int(round(w * scale)))
            self.geometry(f"{w}x{self.panel_height}+{self.pos_x}+{self.pos_y}")

        def _step_anim():
            nonlocal cur_step
            cur_step += 1
            eased = 1.0 - (1.0 - cur_step / steps) ** 2
            _place_at_width(int(start_w + (target_w - start_w) * eased))

            if cur_step < steps:
                self.after(16, _step_anim)
            else:
                _place_at_width(target_w)
                self._is_animating_slide = False
                if not self._is_collapsed:
                    self.content_panel.pack(side="left", fill="both", expand=True, padx=(8, 12), pady=10)
                self._draw_handle()
                self._ensure_topmost_lock()

        _step_anim()

    # =========================================================================
    # ÖĞRENCİ SEÇİMİ VE TAM EKRAN DEFTER ANİMASYONU
    # =========================================================================
    def start_pick(self):
        if self._is_picking or self._is_collapsed:
            return

        active_class = self.dm.get_active_class()
        if not active_class:
            self._dialog(messagebox.showinfo, "Sınıf yok", "Önce ana pencereden bir sınıf ekleyin.")
            return

        all_students = self.dm.get_all_students(active_class)
        remaining = self.dm.get_remaining_students(active_class)
        if not all_students:
            self._dialog(messagebox.showinfo, "Öğrenci yok", "Bu sınıfta henüz öğrenci yok.")
            return
        if not self.dm.get_active_students(active_class):
            self._dialog(
                messagebox.showinfo,
                "Herkes muaf",
                "Bu sınıftaki bütün öğrenciler muaf. Seçim yapmak için ana pencereden "
                "en az bir öğrenciyi yeniden sıraya alın.",
            )
            return

        if self._is_cycle_completed or not remaining:
            self._reset_and_start_new_cycle()
            return

        self._is_picking = True
        self.pick_button.configure(state="disabled", text="Seçiliyor…")
        self.sub_label.configure(text="")

        winner, is_exhausted = self.dm.pick_random(active_class)
        pool = all_students if len(all_students) > 1 else [winner]
        shuffles = 5
        base_delay = 35
        t = self.tm.get_theme()

        def _shuffle_step(step_idx):
            if step_idx < shuffles:
                self.name_label.configure(text=ellipsize(random.choice(pool), 24), text_color=t["text_muted"])
                self.sound.play_tick()
                next_delay = base_delay + int((step_idx / shuffles) ** 2 * 35)
                self.after(next_delay, lambda: _shuffle_step(step_idx + 1))
            else:
                self._trigger_reveal(winner, is_exhausted)

        _shuffle_step(0)

    def _trigger_reveal(self, winner, is_exhausted):
        self._is_picking = False
        self._last_shown_student = winner
        # Sağ üst çekmece panelindeki öğrenci ismini tam ekran animasyonla AYNI ANDA güncelle
        self._update_display_after_reveal(winner, is_exhausted)
        self.update_idletasks()
        self.sound.play_reveal()

        def _on_overlay_done():
            self._update_display_after_reveal(winner, is_exhausted)
            self.lift()
            self._ensure_topmost_lock()

        if self.dm.get_setting("paper_animation_enabled", True):
            NotebookRevealOverlay(
                master=self,
                student_name=winner,
                class_name=self.dm.get_active_class(),
                sound_player=self.sound,
                on_finish=_on_overlay_done,
            )
        else:
            _on_overlay_done()

    def _update_display_after_reveal(self, winner, is_exhausted):
        t = self.tm.get_theme()
        font_size = 17 if len(winner) > 20 else 20
        self.name_label.configure(text=ellipsize(winner, 28), font=font(font_size, weight="extrabold"),
                                  text_color=t["text_primary"])

        active_class = self.dm.get_active_class()
        remaining = self.dm.get_remaining_students(active_class)
        active_total = len(self.dm.get_active_students(active_class))
        self.stats_label.configure(text=f"Kalan {len(remaining)}/{active_total}")

        if is_exhausted:
            self._is_cycle_completed = True
            self.sub_label.configure(text="Herkes söz aldı. Yeni tur başlatabilirsiniz.",
                                     text_color=t["success_text"])
        else:
            self._is_cycle_completed = False
            self.sub_label.configure(text="Söz aldı", text_color=t["text_secondary"])
        self._style_pick_button(t)
        self._ensure_topmost_lock()

    def _style_pick_button(self, t, disabled_text=None):
        if disabled_text:
            self.pick_button.configure(state="disabled", text=disabled_text, fg_color=t["bg_card_inner"],
                                       text_color_disabled=t["text_muted"])
            return
        text = "Yeni tur başlat" if self._is_cycle_completed else "Öğrenci seç"
        self.pick_button.configure(state="normal", text=text, **resolve(BTN_PRIMARY, t))

    def _reset_and_start_new_cycle(self):
        active_class = self.dm.get_active_class()
        picked_before_reset = list(self.dm.get_picked_students(active_class))
        self.dm.reset_picked(active_class)
        self._last_shown_student = None
        self._is_cycle_completed = False
        self.refresh_display()
        t = self.tm.get_theme()
        self.name_label.configure(text="Yeni tur başladı", text_color=t["text_primary"],
                                  font=font(20, weight="extrabold"))
        self.sub_label.configure(text="Öğrenci seçmek için butona basın", text_color=t["text_secondary"])

        if picked_before_reset and self.dm.get_setting("paper_animation_enabled", True):
            TrashResetOverlay(
                master=self,
                picked_students=picked_before_reset,
                sound_player=self.sound,
                on_finish=self._ensure_topmost_lock,
            )
        else:
            self._ensure_topmost_lock()

    def _undo_last(self):
        undone = self.dm.undo_pick(self.dm.get_active_class())
        t = self.tm.get_theme()
        if undone:
            self._last_shown_student = None
            self.refresh_display()
            self.name_label.configure(text=ellipsize(undone, 28), text_color=t["text_primary"],
                                      font=font(20, weight="extrabold"))
            self.sub_label.configure(text="Geri alındı, yeniden sırada", text_color=t["text_secondary"])
        else:
            self._dialog(messagebox.showinfo, "Geri alınacak seçim yok", "Bu turda henüz kimse seçilmedi.")
        self._ensure_topmost_lock()

    def _confirm_manual_reset(self):
        active_class = self.dm.get_active_class()
        if self._dialog(
            messagebox.askyesno,
            "Turu sıfırla",
            f"{active_class} sınıfında sıra baştan başlasın mı?",
        ):
            self._reset_and_start_new_cycle()
        self._ensure_topmost_lock()

    def _on_class_changed(self, choice):
        self.dm.set_active_class(choice)
        self._last_shown_student = None
        self._is_cycle_completed = False
        t = self.tm.get_theme()
        self.name_label.configure(text="Hazır", text_color=t["text_primary"], font=font(20, weight="extrabold"))
        self.sub_label.configure(text="Öğrenci seçmek için butona basın", text_color=t["text_secondary"])
        self.refresh_display()
        self._ensure_topmost_lock()

    def _go_to_main(self):
        # Çekmeceyi show_main_mode gizler; öğretmen "Tahtada kal" derse çekmece açık kalır
        if self.on_return_to_main:
            self.on_return_to_main()
        else:
            self.withdraw()

    def _toggle_pen(self):
        if self.on_toggle_pen:
            self.on_toggle_pen()

    def refresh_classes_dropdown(self):
        classes = self.dm.get_class_names() or ["Sınıf yok"]
        self.class_dropdown.configure(values=classes)
        active = self.dm.get_active_class()
        if active in classes:
            self.class_var.set(active)
        elif classes and classes[0] != "Sınıf yok":
            self.class_var.set(classes[0])
            self.dm.set_active_class(classes[0])
        else:
            self.class_var.set("Sınıf yok")
        self._ensure_topmost_lock()

    def refresh_display(self):
        active_class = self.dm.get_active_class()
        self.class_var.set(active_class or "Sınıf yok")
        t = self.tm.get_theme()

        if not active_class:
            self.stats_label.configure(text="")
            self.name_label.configure(text="Sınıf yok", text_color=t["text_primary"], font=font(20, weight="extrabold"))
            self.sub_label.configure(text="Ana pencereden bir sınıf ekleyin", text_color=t["text_secondary"])
            self._style_pick_button(t, disabled_text="Öğrenci seç")
            self._is_cycle_completed = False
            self._ensure_topmost_lock()
            return

        all_students = self.dm.get_all_students(active_class)
        remaining = self.dm.get_remaining_students(active_class)
        active_total = len(self.dm.get_active_students(active_class))

        self.stats_label.configure(text=f"Kalan {len(remaining)}/{active_total}")

        if not all_students:
            self.name_label.configure(text="Öğrenci yok", text_color=t["text_primary"], font=font(20, weight="extrabold"))
            self.sub_label.configure(text="Ana pencereden öğrenci ekleyin", text_color=t["text_secondary"])
            self._is_cycle_completed = False
            self._style_pick_button(t, disabled_text="Öğrenci seç")
        elif not remaining and active_total > 0:
            self._is_cycle_completed = True
            if not self._last_shown_student:
                self.name_label.configure(text="Herkes söz aldı", text_color=t["text_primary"],
                                          font=font(20, weight="extrabold"))
                self.sub_label.configure(text="Yeni tur başlatabilirsiniz", text_color=t["text_secondary"])
            self._style_pick_button(t)
        else:
            self._is_cycle_completed = False
            if not self._last_shown_student and not self.name_label.cget("text"):
                self.name_label.configure(text="Hazır", text_color=t["text_primary"],
                                          font=font(20, weight="extrabold"))
                self.sub_label.configure(text="Öğrenci seçmek için butona basın", text_color=t["text_secondary"])
            self._style_pick_button(t)
        self._ensure_topmost_lock()

    def apply_theme(self):
        try:
            super().apply_theme()
            self._draw_handle()
            for cv in self._icon_buttons:
                self._draw_icon(cv)
            self.refresh_display()
        except Exception:
            log_exception()

    def destroy(self):
        try:
            self.tm.unregister_callback(self.apply_theme)
        except Exception:
            pass
        super().destroy()
