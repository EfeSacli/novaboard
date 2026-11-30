# -*- coding: utf-8 -*-
import random
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk

from vocabulary_data import (
    get_units_for_grade,
    get_questions_for_selection,
)
from ui_kit import (
    ThemedMixin, font, mono_font, paste_into_widget,
    BTN_ACCENT, BTN_SUCCESS, BTN_DANGER, BTN_DANGER_SOFT, BTN_CARD, BTN_INNER,
    CARD, CARD_INNER, ENTRY, OPTION_MENU_INNER, resolve,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_ACCENT,
)

OPTION_KEYS = ("A", "B", "C", "D")

# 24 Adet İsimsiz, Sıcak ve Kaliteli Vektörel Profil Fotoğrafı
AVATAR_PROFILES = [
    {"id": "p01", "bg": "#885490", "shadow": "#6a3e71", "skin": "#f5d6c6", "hair": "#ffffff", "shirt": "#8c8275", "collar": "#e2ddd5", "style": "elder_glasses"},
    {"id": "p02", "bg": "#878a35", "shadow": "#686b24", "skin": "#f3d1be", "hair": "#4a2e1b", "shirt": "#ffffff", "collar": "#e2e8f0", "style": "short_parted"},
    {"id": "p03", "bg": "#277996", "shadow": "#1b586e", "skin": "#e8be9e", "hair": "#7c4dff", "shirt": "#1e293b", "collar": "#38bdf8", "style": "headset_m"},
    {"id": "p04", "bg": "#df6861", "shadow": "#b54d47", "skin": "#f6d7c3", "hair": "#3b2314", "shirt": "#1e3a8a", "collar": "#ffffff", "style": "wavy_m"},
    {"id": "p05", "bg": "#f17d76", "shadow": "#c65d57", "skin": "#f8dccb", "hair": "#3e2723", "shirt": "#0f172a", "collar": "#f43f5e", "style": "long_wavy_f"},
    {"id": "p06", "bg": "#8f7561", "shadow": "#6f5948", "skin": "#f2cbb2", "hair": "#1b1b1b", "shirt": "#b91c1c", "collar": "#fca5a5", "style": "beret_f"},
    {"id": "p07", "bg": "#b66d2d", "shadow": "#8f521d", "skin": "#f0c8a8", "hair": "#18181b", "shirt": "#27272a", "collar": "#f59e0b", "style": "spiky_m"},
    {"id": "p08", "bg": "#5b8c6b", "shadow": "#426b50", "skin": "#eac09e", "hair": "#5c3a1e", "shirt": "#334155", "collar": "#cbd5e1", "style": "glasses_m"},
    {"id": "p09", "bg": "#3b82a6", "shadow": "#29607d", "skin": "#f7d8c6", "hair": "#8b1e1e", "shirt": "#1e3a5f", "collar": "#93c5fd", "style": "bob_f"},
    {"id": "p10", "bg": "#d95f59", "shadow": "#ad4540", "skin": "#f3cfb8", "hair": "#1f1f1f", "shirt": "#1e293b", "collar": "#ffffff", "style": "suit_tie_m"},
    {"id": "p11", "bg": "#388fb0", "shadow": "#276c87", "skin": "#f2c6a6", "hair": "#6b4423", "shirt": "#1d4ed8", "collar": "#fef08a", "style": "cap_braids_f"},
    {"id": "p12", "bg": "#6d6875", "shadow": "#524e59", "skin": "#f7dac6", "hair": "#eab308", "shirt": "#0284c7", "collar": "#bae6fd", "style": "curly_f"},
    {"id": "p13", "bg": "#7b8a35", "shadow": "#5d6924", "skin": "#e8be9e", "hair": "#222222", "shirt": "#172554", "collar": "#facc15", "style": "uniform_m"},
    {"id": "p14", "bg": "#7b5e7b", "shadow": "#5d445d", "skin": "#f5d7c6", "hair": "#e2e8f0", "shirt": "#7f1d1d", "collar": "#fecaca", "style": "bun_glasses_f"},
    {"id": "p15", "bg": "#d96552", "shadow": "#ad4b3b", "skin": "#b07d5b", "hair": "#141414", "shirt": "#0d9488", "collar": "#99f6e4", "style": "long_dark_f"},
    {"id": "p16", "bg": "#6c4f87", "shadow": "#503866", "skin": "#f5d5c3", "hair": "#18181b", "shirt": "#1e1b4b", "collar": "#c7d2fe", "style": "teen_glasses_m"},
    {"id": "p17", "bg": "#0f766e", "shadow": "#115e59", "skin": "#f3d2c1", "hair": "#78350f", "shirt": "#1e293b", "collar": "#5eead4", "style": "ponytail_f"},
    {"id": "p18", "bg": "#b45309", "shadow": "#92400e", "skin": "#e6b89c", "hair": "#27272a", "shirt": "#1c1917", "collar": "#fde68a", "style": "beard_m"},
    {"id": "p19", "bg": "#1d4ed8", "shadow": "#1e40af", "skin": "#f7d7c4", "hair": "#b45309", "shirt": "#0f172a", "collar": "#93c5fd", "style": "glasses_bob_f"},
    {"id": "p20", "bg": "#be185d", "shadow": "#9d174d", "skin": "#f5d0b8", "hair": "#1f2937", "shirt": "#31102f", "collar": "#fbcfe8", "style": "hijab_f"},
    {"id": "p21", "bg": "#047857", "shadow": "#065f46", "skin": "#ecc5a8", "hair": "#451a03", "shirt": "#0f172a", "collar": "#a7f3d0", "style": "hoodie_m"},
    {"id": "p22", "bg": "#4338ca", "shadow": "#3730a3", "skin": "#f6d8c5", "hair": "#d97706", "shirt": "#1e1b4b", "collar": "#e0e7ff", "style": "twin_buns_f"},
    {"id": "p23", "bg": "#a21caf", "shadow": "#86198f", "skin": "#e2b496", "hair": "#111827", "shirt": "#1f2937", "collar": "#f5d0fe", "style": "afro_m"},
    {"id": "p24", "bg": "#0369a1", "shadow": "#075985", "skin": "#f5d4c0", "hair": "#334155", "shirt": "#0f172a", "collar": "#bae6fd", "style": "beanie_m"},
]


def draw_profile_avatar(
    canvas: tk.Canvas,
    cx: float,
    cy: float,
    r: float,
    profile: dict,
    is_selected: bool = False,
    accent_color: str = "#059669",
):
    """Düz uzun gölgeli, detaylı yüz hatlarına sahip dairesel öğrenci profili çizer."""
    bg = profile.get("bg", "#885490")
    shadow = profile.get("shadow", "#6a3e71")
    skin = profile.get("skin", "#f5d6c6")
    hair = profile.get("hair", "#222222")
    shirt = profile.get("shirt", "#1e293b")
    collar = profile.get("collar", "#ffffff")
    style = profile.get("style", "short_parted")

    if is_selected:
        canvas.create_oval(
            cx - r - 3.5, cy - r - 3.5, cx + r + 3.5, cy + r + 3.5,
            fill="", outline=accent_color, width=3,
        )

    canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill=bg, outline="#18181b", width=max(1, int(r * 0.04)))
    canvas.create_arc(cx - r, cy - r, cx + r, cy + r, start=-78, extent=88, fill=shadow, outline="")

    hr = r * 0.34
    hy = cy - r * 0.14

    if style in ("long_wavy_f", "beret_f", "bob_f", "long_dark_f", "glasses_bob_f", "ponytail_f", "hijab_f"):
        if style == "ponytail_f":
            canvas.create_oval(cx + hr * 0.65, hy - hr * 0.3, cx + hr * 1.45, hy + hr * 0.85, fill=hair, outline="")
        elif style == "hijab_f":
            canvas.create_oval(cx - hr * 1.22, hy - hr * 1.15, cx + hr * 1.22, cy + r * 0.48, fill=shirt, outline="")
        else:
            canvas.create_oval(cx - hr * 1.18, hy - hr * 1.05, cx + hr * 1.18, cy + r * 0.32, fill=hair, outline="")
    elif style == "curly_f":
        for dx, dy in [(-0.30, -0.22), (0.30, -0.22), (-0.36, -0.02), (0.36, -0.02), (-0.28, 0.18), (0.28, 0.18)]:
            canvas.create_oval(
                cx + r * dx - r * 0.17, cy + r * dy - r * 0.17,
                cx + r * dx + r * 0.17, cy + r * dy + r * 0.17,
                fill=hair, outline="",
            )
    elif style == "twin_buns_f":
        canvas.create_oval(cx - hr * 1.25, hy - hr * 1.35, cx - hr * 0.45, hy - hr * 0.55, fill=hair, outline="")
        canvas.create_oval(cx + hr * 0.45, hy - hr * 1.35, cx + hr * 1.25, hy - hr * 0.55, fill=hair, outline="")
    elif style == "afro_m":
        canvas.create_oval(cx - hr * 1.32, hy - hr * 1.35, cx + hr * 1.32, hy + hr * 0.65, fill=hair, outline="")

    sw = r * 0.58
    sh_top = cy + r * 0.28
    sh_bot = cy + r * 0.96
    canvas.create_oval(cx - sw, sh_top, cx + sw, sh_bot + r * 0.28, fill=shirt, outline="")

    canvas.create_polygon(
        cx - r * 0.18, sh_top,
        cx, cy + r * 0.58,
        cx + r * 0.18, sh_top,
        fill=collar, outline="",
    )
    if style in ("suit_tie_m", "headset_m", "uniform_m"):
        canvas.create_polygon(
            cx - r * 0.04, sh_top + r * 0.08,
            cx + r * 0.04, sh_top + r * 0.08,
            cx, cy + r * 0.86,
            fill="#dc2626" if style == "suit_tie_m" else accent_color, outline="",
        )

    nw = r * 0.13
    canvas.create_rectangle(cx - nw, cy + r * 0.08, cx + nw, cy + r * 0.36, fill=skin, outline="")

    er = r * 0.07
    canvas.create_oval(cx - hr - er * 0.7, hy - er, cx - hr + er * 0.7, hy + er * 1.2, fill=skin, outline="")
    canvas.create_oval(cx + hr - er * 0.7, hy - er, cx + hr + er * 0.7, hy + er * 1.2, fill=skin, outline="")

    canvas.create_oval(cx - hr, hy - hr, cx + hr, hy + hr * 1.05, fill=skin, outline="")

    eye_r = max(1.5, r * 0.038)
    ex_off = r * 0.12
    ey_pos = hy - r * 0.01
    canvas.create_oval(cx - ex_off - eye_r, ey_pos - eye_r, cx - ex_off + eye_r, ey_pos + eye_r, fill="#1e293b", outline="")
    canvas.create_oval(cx + ex_off - eye_r, ey_pos - eye_r, cx + ex_off + eye_r, ey_pos + eye_r, fill="#1e293b", outline="")
    canvas.create_arc(
        cx - r * 0.10, hy + r * 0.08, cx + r * 0.10, hy + r * 0.21,
        start=200, extent=140, style="arc", outline="#9a6b53", width=max(1, int(r * 0.035)),
    )

    if style == "elder_glasses":
        canvas.create_arc(cx - hr * 1.04, hy - hr * 0.95, cx + hr * 1.04, hy + hr * 0.85, start=0, extent=180, fill=hair, outline="")
        canvas.create_oval(cx - hr * 0.76, hy - hr * 0.96, cx + hr * 0.76, hy + hr * 0.45, fill=skin, outline="")
        canvas.create_arc(cx - r * 0.17, hy + r * 0.06, cx + r * 0.17, hy + r * 0.24, start=0, extent=180, fill="#ffffff", outline="")
    elif style == "beret_f":
        canvas.create_arc(cx - hr * 1.05, hy - hr * 1.05, cx + hr * 1.05, hy + hr * 0.25, start=0, extent=180, fill=hair, outline="")
        canvas.create_oval(cx - r * 0.34, hy - hr * 1.32, cx + r * 0.38, hy - hr * 0.62, fill="#dc2626", outline="")
    elif style == "spiky_m":
        for angle_dx in (-0.28, -0.14, 0.0, 0.14, 0.28):
            canvas.create_polygon(
                cx + r * (angle_dx - 0.10), hy - hr * 0.55,
                cx + r * (angle_dx + 0.10), hy - hr * 0.55,
                cx + r * angle_dx * 1.35, hy - hr * 1.65,
                fill=hair, outline="",
            )
        canvas.create_arc(cx - hr, hy - hr * 1.02, cx + hr, hy + hr * 0.25, start=0, extent=180, fill=hair, outline="")
    elif style == "cap_braids_f":
        canvas.create_arc(cx - hr * 1.05, hy - hr * 1.15, cx, hy + hr * 0.2, start=90, extent=90, fill="#ef4444", outline="")
        canvas.create_arc(cx, hy - hr * 1.15, cx + hr * 1.05, hy + hr * 0.2, start=0, extent=90, fill="#2563eb", outline="")
    elif style == "uniform_m":
        canvas.create_rectangle(cx - r * 0.31, hy - hr * 1.12, cx + r * 0.31, hy - hr * 0.65, fill="#1e3a8a", outline="")
        canvas.create_oval(cx - r * 0.35, hy - hr * 1.48, cx + r * 0.35, hy - hr * 0.82, fill="#1d4ed8", outline="")
        canvas.create_oval(cx - r * 0.05, hy - hr * 1.20, cx + r * 0.05, hy - hr * 1.00, fill="#facc15", outline="")
    elif style == "bun_glasses_f":
        canvas.create_oval(cx - r * 0.17, hy - hr * 1.55, cx + r * 0.17, hy - hr * 0.96, fill=hair, outline="")
        canvas.create_arc(cx - hr, hy - hr * 1.05, cx + hr, hy + hr * 0.32, start=0, extent=180, fill=hair, outline="")
    elif style == "beard_m":
        canvas.create_arc(cx - hr, hy - hr * 1.06, cx + hr, hy + hr * 0.32, start=0, extent=180, fill=hair, outline="")
        canvas.create_arc(cx - hr * 0.92, hy - hr * 0.25, cx + hr * 0.92, hy + hr * 1.08, start=195, extent=150, fill=hair, outline="")
    elif style == "beanie_m":
        canvas.create_arc(cx - hr * 1.08, hy - hr * 1.22, cx + hr * 1.08, hy + hr * 0.15, start=0, extent=180, fill="#0284c7", outline="")
        canvas.create_rectangle(cx - hr * 1.08, hy - hr * 0.65, cx + hr * 1.08, hy - hr * 0.40, fill="#0369a1", outline="")
    elif style == "hijab_f":
        canvas.create_arc(cx - hr * 1.08, hy - hr * 1.08, cx + hr * 1.08, hy + hr * 0.35, start=0, extent=180, fill=shirt, outline="")
    else:
        canvas.create_arc(cx - hr * 1.05, hy - hr * 1.08, cx + hr * 1.05, hy + hr * 0.34, start=0, extent=180, fill=hair, outline="")

    if style in ("elder_glasses", "glasses_m", "bun_glasses_f", "teen_glasses_m", "glasses_bob_f"):
        gr = r * 0.105
        canvas.create_oval(cx - ex_off - gr, ey_pos - gr, cx - ex_off + gr, ey_pos + gr, outline="#1e293b", width=max(1, int(r * 0.04)))
        canvas.create_oval(cx + ex_off - gr, ey_pos - gr, cx + ex_off + gr, ey_pos + gr, outline="#1e293b", width=max(1, int(r * 0.04)))
        canvas.create_line(cx - ex_off + gr, ey_pos, cx + ex_off - gr, ey_pos, fill="#1e293b", width=max(1, int(r * 0.03)))

    if style == "headset_m":
        canvas.create_oval(cx - hr * 1.16, hy - r * 0.10, cx - hr * 0.86, hy + r * 0.14, fill="#0f172a", outline="")
        canvas.create_oval(cx + hr * 0.86, hy - r * 0.10, cx + hr * 1.16, hy + r * 0.14, fill="#0f172a", outline="")
        canvas.create_line(cx - hr * 0.95, hy + r * 0.08, cx - r * 0.04, hy + r * 0.20, fill="#0f172a", width=max(1, int(r * 0.03)))


class VocabularyGameFrame(ThemedMixin, ctk.CTkFrame):
    """
    Novaboard - 2'den 12. Sınıfa Kadar Tüm MEB Ünitelerini İçeren Modern Kelime & Kalıp Yarışması.
    """

    def __init__(self, master, data_manager, sound_player, theme_manager):
        super().__init__(master, fg_color="transparent")
        self.dm = data_manager
        self.sound = sound_player
        self.tm = theme_manager

        self.selected_grade = "11"
        self.selected_unit = "FUTURE JOBS"
        self.is_timed = True
        self.selected_mode = "KELİME"
        self.selected_duration = 30

        self.active_student = ""
        self.selected_avatar = AVATAR_PROFILES[0]
        self.student_avatars = {}

        self.current_stage = "setup"  # "setup" | "avatar" | "playing" | "result"
        self.is_running = False
        self.is_paused = False
        self.answering_locked = False
        self._timer_id = None
        self._after_next_q = None

        self.deck = []
        self.total_questions = 100
        self.question_index = 0
        self.current_q = None
        self.shuffled_options = []
        self.current_correct = ""

        self.time_left = 30
        self.correct_count = 0
        self.wrong_count = 0
        self.round_score = 0
        self.leaderboard_records = []

        self._setup_layout()
        self.refresh_class_and_students()
        self.tm.register_callback(self.apply_theme)

    # =========================================================================
    # ANA YERLEŞİM: SOL SAHNE + SAĞ LİDERLİK TABLOSU
    # =========================================================================
    def _setup_layout(self):
        self.stage_col = ctk.CTkFrame(self, fg_color="transparent")
        self.stage_col.pack(side="left", fill="both", expand=True, padx=(0, 8), pady=0)

        self.right_col = self.styled(
            ctk.CTkFrame(self, width=260, corner_radius=14, border_width=1), CARD
        )
        self.right_col.pack(side="right", fill="y", padx=(4, 0), pady=0)
        self.right_col.pack_propagate(False)

        self._setup_right_leaderboard()
        self._show_setup_stage()

    def _setup_right_leaderboard(self):
        t = self.tm.get_theme()
        header_frame = ctk.CTkFrame(self.right_col, fg_color="transparent", height=42)
        header_frame.pack(fill="x", padx=12, pady=(12, 4))

        self.styled(
            ctk.CTkLabel(header_frame, text="Liderlik Tablosu", font=font(14, bold=True)), TEXT_PRIMARY
        ).pack(side="left")

        self.btn_reset_lb = self.styled(
            ctk.CTkButton(
                header_frame,
                text="Sıfırla",
                width=58,
                height=26,
                corner_radius=6,
                font=font(10, bold=True),
                border_width=1,
                command=self._reset_leaderboard_and_cycle,
            ),
            BTN_INNER,
        )
        self.btn_reset_lb.pack(side="right")

        self.lb_pill_box = ctk.CTkFrame(
            self.right_col, fg_color=t["bg_card_inner"], corner_radius=8, border_width=1, border_color=t["border"]
        )
        self.lb_pill_box.pack(fill="x", padx=12, pady=(0, 8))

        self.lb_subtitle = ctk.CTkLabel(
            self.lb_pill_box,
            text="Sınıf: - • Kalan: 0/0",
            font=mono_font(10, bold=True),
            text_color=t["text_secondary"],
        )
        self.lb_subtitle.pack(padx=10, pady=5)

        self.lb_scroll = self.styled(
            ctk.CTkScrollableFrame(self.right_col, corner_radius=10), fg_color="bg_card"
        )
        self.lb_scroll.pack(fill="both", expand=True, padx=6, pady=(0, 10))

        self._render_leaderboard()

    # =========================================================================
    # OTOMATİK YENİLENEN RASTGELE ÖĞRENCİ SEÇME SİSTEMİ
    # =========================================================================
    def _get_class_valid_students(self, cname=None):
        return self.dm.get_active_students(cname)

    def _get_competed_students(self, cname=None):
        return self.dm.get_vocab_competed(cname)

    def _get_remaining_uncompeted_students(self, cname=None):
        valid = self._get_class_valid_students(cname)
        competed = set(self._get_competed_students(cname))
        return [s for s in valid if s not in competed]

    def _pick_random_student_auto_cycle(self):
        cname = self.dm.get_active_class()
        valid = self._get_class_valid_students(cname)
        if not valid:
            messagebox.showinfo(
                "Sınıf Listesi Boş",
                "Aktif sınıfta henüz öğrenci yok. Önce 'Sınıf Listesi' sekmesinden öğrenci ekleyin.",
            )
            return False

        remaining = self._get_remaining_uncompeted_students(cname)
        if not remaining:
            self.dm.reset_vocab_competed(cname)
            remaining = self._get_class_valid_students(cname)

        pool = [s for s in remaining if s != self.active_student] if len(remaining) > 1 else remaining
        self.active_student = random.choice(pool)
        self.selected_avatar = self.student_avatars.get(
            self.active_student, random.choice(AVATAR_PROFILES)
        )
        self._render_leaderboard()
        return True

    # =========================================================================
    # EKRAN 1: YENİ OYUN LOBİSİ (İKİ KOLONLU MODERN KURULUM KARTLARI)
    # =========================================================================
    def _show_setup_stage(self):
        self._stop_timers()
        self.current_stage = "setup"
        t = self.tm.get_theme()

        for ch in self.stage_col.winfo_children():
            ch.destroy()

        card = self.styled(
            ctk.CTkFrame(self.stage_col, corner_radius=14, border_width=1), CARD
        )
        card.pack(fill="both", expand=True, padx=2, pady=2)

        # 1) ALT BUTON BARI (SABİT)
        bot_row = ctk.CTkFrame(card, fg_color="transparent")
        bot_row.pack(side="bottom", fill="x", padx=20, pady=(6, 16))

        ctk.CTkButton(
            bot_row,
            text="Seçimi Onayla ve Öğrenci Seç",
            height=48,
            corner_radius=12,
            font=font(15, bold=True),
            **resolve(BTN_SUCCESS, t),
            command=self._confirm_setup_and_pick_student,
        ).pack(fill="x")

        # 2) ÜST BAŞLIK BARI
        top_row = ctk.CTkFrame(card, fg_color="transparent")
        top_row.pack(side="top", fill="x", padx=20, pady=(16, 8))

        cname = self.dm.get_active_class() or "Sınıf Yok"
        rem_cnt = len(self._get_remaining_uncompeted_students())
        tot_cnt = len(self._get_class_valid_students())

        title_col = ctk.CTkFrame(top_row, fg_color="transparent")
        title_col.pack(side="left")

        ctk.CTkLabel(
            title_col,
            text="Kelime Yarışması",
            font=font(20, bold=True),
            text_color=t["text_primary"],
            anchor="w",
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_col,
            text=f"{cname}  •  Sırada {rem_cnt}/{tot_cnt} öğrenci",
            font=font(11, bold=True),
            text_color=t["accent"],
            anchor="w",
        ).pack(anchor="w")

        ctk.CTkButton(
            top_row,
            text=self._get_custom_words_btn_text(),
            width=128,
            height=34,
            corner_radius=8,
            font=font(11, bold=True),
            border_width=1,
            **resolve(BTN_INNER, t),
            command=self._open_custom_words_modal,
        ).pack(side="right", pady=4)

        # 3) ORTA 2 KOLONLU MODERN AYAR KARTLARI
        cols_wrap = ctk.CTkFrame(card, fg_color="transparent")
        cols_wrap.pack(side="top", fill="both", expand=True, padx=18, pady=6)
        cols_wrap.grid_columnconfigure((0, 1), weight=1, uniform="setup_col")
        cols_wrap.grid_rowconfigure(0, weight=1)

        # SOL KART: SINIF VE ÜNİTE SEÇİMİ
        left_box = ctk.CTkFrame(
            cols_wrap, fg_color=t["bg_card_inner"], corner_radius=12, border_width=1, border_color=t["border"]
        )
        left_box.grid(row=0, column=0, padx=(0, 6), pady=2, sticky="nsew")

        ctk.CTkLabel(
            left_box,
            text="1. Müfredat",
            font=font(14, bold=True),
            text_color=t["text_primary"],
        ).pack(anchor="w", padx=16, pady=(14, 10))

        # Sınıf seviyesi dropdown
        ctk.CTkLabel(
            left_box, text="Sınıf Seviyesi", font=font(11, bold=True), text_color=t["text_secondary"]
        ).pack(anchor="w", padx=16, pady=(2, 4))

        grades = [str(g) for g in range(2, 13)]
        self.grade_menu = ctk.CTkOptionMenu(
            left_box,
            values=grades,
            height=38,
            corner_radius=8,
            font=font(13, bold=True),
            dropdown_font=font(12),
            command=self._on_grade_changed,
            fg_color=t["bg_card"],
            button_color=t["bg_hover"],
            button_hover_color=t["accent"],
            text_color=t["text_primary"],
            dropdown_fg_color=t["bg_card"],
            dropdown_text_color=t["text_primary"],
            dropdown_hover_color=t["bg_hover"],
        )
        self.grade_menu.set(self.selected_grade)
        self.grade_menu.pack(fill="x", padx=16, pady=(0, 12))

        # Ünite dropdown
        ctk.CTkLabel(
            left_box, text="Ünite", font=font(11, bold=True), text_color=t["text_secondary"]
        ).pack(anchor="w", padx=16, pady=(2, 4))

        units = get_units_for_grade(self.selected_grade)
        if self.selected_unit not in units:
            self.selected_unit = units[0]

        self.unit_menu = ctk.CTkOptionMenu(
            left_box,
            values=units,
            height=38,
            corner_radius=8,
            font=font(12, bold=True),
            dropdown_font=font(12),
            command=self._on_unit_changed,
            fg_color=t["bg_card"],
            button_color=t["bg_hover"],
            button_hover_color=t["accent"],
            text_color=t["text_primary"],
            dropdown_fg_color=t["bg_card"],
            dropdown_text_color=t["text_primary"],
            dropdown_hover_color=t["bg_hover"],
        )
        self.unit_menu.set(self.selected_unit)
        self.unit_menu.pack(fill="x", padx=16, pady=(0, 14))

        # Havuz özeti rozeti
        self.setup_pool_badge = ctk.CTkLabel(
            left_box,
            text="",
            font=mono_font(11, bold=True),
            fg_color=t["bg_card"],
            text_color=t["accent"],
            corner_radius=8,
            height=34,
        )
        self.setup_pool_badge.pack(fill="x", padx=16, pady=(4, 14))

        # SAĞ KART: OYUN KURALLARI & SÜRE
        right_box = ctk.CTkFrame(
            cols_wrap, fg_color=t["bg_card_inner"], corner_radius=12, border_width=1, border_color=t["border"]
        )
        right_box.grid(row=0, column=1, padx=(6, 0), pady=2, sticky="nsew")

        ctk.CTkLabel(
            right_box,
            text="2. Oyun Ayarları",
            font=font(14, bold=True),
            text_color=t["text_primary"],
        ).pack(anchor="w", padx=16, pady=(14, 10))

        # İçerik Türü
        ctk.CTkLabel(
            right_box, text="Soru Türü", font=font(11, bold=True), text_color=t["text_secondary"]
        ).pack(anchor="w", padx=16, pady=(2, 4))

        mode_btns = ctk.CTkFrame(right_box, fg_color="transparent")
        mode_btns.pack(fill="x", padx=16, pady=(0, 12))
        mode_btns.grid_columnconfigure((0, 1), weight=1)

        self.btn_word = ctk.CTkButton(
            mode_btns, text="KELİME", height=36, corner_radius=8, font=font(12, bold=True),
            border_width=1, command=lambda: self._set_mode("KELİME"),
        )
        self.btn_word.grid(row=0, column=0, padx=(0, 4), sticky="ew")

        self.btn_phrase = ctk.CTkButton(
            mode_btns, text="KALIP", height=36, corner_radius=8, font=font(12, bold=True),
            border_width=1, command=lambda: self._set_mode("KALIP"),
        )
        self.btn_phrase.grid(row=0, column=1, padx=(4, 0), sticky="ew")

        # Süre Modu
        ctk.CTkLabel(
            right_box, text="Zamanlama", font=font(11, bold=True), text_color=t["text_secondary"]
        ).pack(anchor="w", padx=16, pady=(2, 4))

        timed_btns = ctk.CTkFrame(right_box, fg_color="transparent")
        timed_btns.pack(fill="x", padx=16, pady=(0, 10))
        timed_btns.grid_columnconfigure((0, 1), weight=1)

        self.btn_timed = ctk.CTkButton(
            timed_btns, text="SÜRELİ", height=36, corner_radius=8, font=font(12, bold=True),
            border_width=1, command=lambda: self._set_timed(True),
        )
        self.btn_timed.grid(row=0, column=0, padx=(0, 4), sticky="ew")

        self.btn_untimed = ctk.CTkButton(
            timed_btns, text="SÜRESİZ", height=36, corner_radius=8, font=font(12, bold=True),
            border_width=1, command=lambda: self._set_timed(False),
        )
        self.btn_untimed.grid(row=0, column=1, padx=(4, 0), sticky="ew")

        # Süre seçenekleri
        self.r_dur = ctk.CTkFrame(right_box, fg_color="transparent")
        self.r_dur.pack(fill="x", padx=16, pady=(0, 10))
        self.r_dur.grid_columnconfigure((0, 1, 2), weight=1)

        self.dur_btn_map = {}
        for idx, sec in enumerate((30, 45, 60)):
            b = ctk.CTkButton(
                self.r_dur, text=f"{sec} sn.", height=34, corner_radius=8, font=font(12, bold=True),
                border_width=1, command=lambda s=sec: self._set_duration(s),
            )
            b.grid(row=0, column=idx, padx=3, sticky="ew")
            self.dur_btn_map[sec] = b

        # Puan kuralı rozeti
        ctk.CTkLabel(
            right_box,
            text="Doğru: +10 Puan   •   Yanlış: -1 Puan",
            font=mono_font(11, bold=True),
            fg_color=t["bg_card"],
            text_color=t["text_secondary"],
            corner_radius=8,
            height=34,
        ).pack(side="bottom", fill="x", padx=16, pady=(4, 14))

        self._refresh_setup_button_styles()

    def _on_grade_changed(self, val: str):
        self.selected_grade = str(val)
        units = get_units_for_grade(self.selected_grade)
        self.selected_unit = units[0]
        self.unit_menu.configure(values=units)
        self.unit_menu.set(self.selected_unit)
        if self.selected_grade == "2":
            self.selected_mode = "KELİME"
        self._refresh_setup_button_styles()
        self.sound.play_tick()

    def _on_unit_changed(self, val: str):
        self.selected_unit = str(val)
        self._refresh_setup_button_styles()
        self.sound.play_tick()

    def _set_timed(self, timed: bool):
        self.is_timed = bool(timed)
        self._refresh_setup_button_styles()
        self.sound.play_tick()

    def _set_mode(self, mode: str):
        self.selected_mode = mode
        self._refresh_setup_button_styles()
        self.sound.play_tick()

    def _set_duration(self, sec: int):
        self.selected_duration = int(sec)
        self._refresh_setup_button_styles()
        self.sound.play_tick()

    def _refresh_setup_button_styles(self):
        t = self.tm.get_theme()
        act = resolve(BTN_ACCENT, t)
        act["border_color"] = t["accent"]
        inact = resolve(BTN_CARD, t)

        self.btn_timed.configure(**(act if self.is_timed else inact))
        self.btn_untimed.configure(**(inact if self.is_timed else act))

        if self.is_timed:
            self.r_dur.pack(fill="x", padx=16, pady=(0, 10))
        else:
            self.r_dur.pack_forget()

        if self.selected_grade == "2":
            self.btn_phrase.grid_remove()
        else:
            self.btn_phrase.grid(row=0, column=1, padx=(4, 0), sticky="ew")

        self.btn_word.configure(**(act if self.selected_mode == "KELİME" else inact))
        self.btn_phrase.configure(**(act if self.selected_mode == "KALIP" else inact))

        for sec, b in self.dur_btn_map.items():
            b.configure(**(act if sec == self.selected_duration else inact))

        if hasattr(self, "setup_pool_badge") and self.setup_pool_badge.winfo_exists():
            q_cnt = len(get_questions_for_selection(self.selected_grade, self.selected_unit, self.selected_mode))
            self.setup_pool_badge.configure(text=f"{self.selected_grade}. Sınıf • {q_cnt} Benzersiz Soru")

    def _confirm_setup_and_pick_student(self):
        custom_raw = self.dm.get_custom_vocabulary()
        only_custom = bool(self.dm.get_setting("vocab_only_custom", False))
        self.deck = get_questions_for_selection(
            grade=self.selected_grade,
            unit=self.selected_unit,
            mode=self.selected_mode,
            custom_words=custom_raw,
            only_custom=only_custom,
        )
        self.total_questions = len(self.deck)
        self.question_index = 0
        if self._pick_random_student_auto_cycle():
            self.sound.play_reveal()
            self._show_avatar_stage()

    # =========================================================================
    # EKRAN 2: RASTGELE ÖĞRENCİ KURASI + 24 PROFİL SEÇİMİ + SABİT OYUNA BAŞLA
    # =========================================================================
    def _reroll_random_student(self):
        if self._pick_random_student_auto_cycle():
            self.sound.play_reveal()
            self._show_avatar_stage()

    def _show_avatar_stage(self):
        self._stop_timers()
        self.current_stage = "avatar"
        t = self.tm.get_theme()

        for ch in self.stage_col.winfo_children():
            ch.destroy()

        card = self.styled(
            ctk.CTkFrame(self.stage_col, corner_radius=14, border_width=1), CARD
        )
        card.pack(fill="both", expand=True, padx=2, pady=2)

        # 1) ALT "OYUNA BAŞLA" BARI (Her çözünürlükte kesin görünür)
        bot_bar = ctk.CTkFrame(card, fg_color="transparent")
        bot_bar.pack(side="bottom", fill="x", padx=16, pady=(6, 14))

        self.btn_start_after_avatar = ctk.CTkButton(
            bot_bar,
            text=f"Oyuna Başla  —  {self.active_student}",
            height=46,
            corner_radius=12,
            font=font(15, bold=True),
            **resolve(BTN_SUCCESS, t),
            command=self._start_gameplay_stage,
        )
        self.btn_start_after_avatar.pack(fill="x")

        # 2) ÜST ÖĞRENCİ ÖZET KARTI
        head_bar = ctk.CTkFrame(
            card, fg_color=t["bg_card_inner"], corner_radius=12, border_width=1, border_color=t["border"]
        )
        head_bar.pack(side="top", fill="x", padx=16, pady=(14, 8))

        h_in = ctk.CTkFrame(head_bar, fg_color="transparent")
        h_in.pack(fill="x", padx=14, pady=10)

        self.av_preview_canvas = tk.Canvas(
            h_in, width=62, height=62, bg=t["bg_card_inner"], highlightthickness=0
        )
        self.av_preview_canvas.pack(side="left", padx=(0, 14))
        draw_profile_avatar(self.av_preview_canvas, 31, 31, 27, self.selected_avatar, is_selected=True, accent_color=t["accent"])

        txt_col = ctk.CTkFrame(h_in, fg_color="transparent")
        txt_col.pack(side="left", fill="x", expand=True)

        cname = self.dm.get_active_class()
        rem_cnt = len(self._get_remaining_uncompeted_students(cname))
        tot_cnt = len(self._get_class_valid_students(cname))

        ctk.CTkLabel(
            txt_col,
            text=self.active_student,
            font=font(19, bold=True),
            text_color=t["text_primary"],
            anchor="w",
        ).pack(anchor="w")

        ctk.CTkLabel(
            txt_col,
            text=f"{self.selected_grade}. Sınıf  •  {self.selected_unit}  •  Kalan: {rem_cnt}/{tot_cnt}",
            font=font(11),
            text_color=t["text_secondary"],
            anchor="w",
        ).pack(anchor="w", pady=(2, 0))

        ctk.CTkButton(
            h_in,
            text="Başka Öğrenci",
            width=110,
            height=34,
            corner_radius=8,
            font=font(11, bold=True),
            border_width=1,
            **resolve(BTN_INNER, t),
            command=self._reroll_random_student,
        ).pack(side="right", padx=(6, 0))

        ctk.CTkButton(
            h_in,
            text="Ayarlar",
            width=76,
            height=34,
            corner_radius=8,
            font=font(11, bold=True),
            border_width=1,
            **resolve(BTN_INNER, t),
            command=self._show_setup_stage,
        ).pack(side="right")

        # 3) ORTA: 24 İSİMSİZ KALİTELİ PROFİL FOTOĞRAFI (8x3 Izgara)
        grid_frame = ctk.CTkFrame(card, fg_color="transparent")
        grid_frame.pack(side="top", fill="both", expand=True, padx=16, pady=4)

        cols = 8
        rows = 3
        for c in range(cols):
            grid_frame.grid_columnconfigure(c, weight=1)
        for r in range(rows):
            grid_frame.grid_rowconfigure(r, weight=1)

        self._avatar_cells = []
        for idx, prof in enumerate(AVATAR_PROFILES):
            r = idx // cols
            c = idx % cols
            is_sel = prof["id"] == self.selected_avatar["id"]
            c_bg = t["bg_hover"] if is_sel else t["bg_card_inner"]

            cell = ctk.CTkFrame(
                grid_frame,
                fg_color=c_bg,
                corner_radius=12,
                border_width=2 if is_sel else 1,
                border_color=t["accent"] if is_sel else t["border"],
                cursor="hand2",
            )
            cell.grid(row=r, column=c, padx=4, pady=4, sticky="nsew")

            cv = tk.Canvas(cell, width=54, height=54, bg=c_bg, highlightthickness=0, cursor="hand2")
            cv.place(relx=0.5, rely=0.5, anchor="center")
            draw_profile_avatar(cv, 27, 27, 23, prof, is_selected=is_sel, accent_color=t["accent"])

            for w in (cell, cv):
                w.bind("<Button-1>", lambda _e, p=prof: self._on_avatar_picked(p))
                w.bind("<Double-Button-1>", lambda _e, p=prof: (self._on_avatar_picked(p), self._start_gameplay_stage()))
            self._avatar_cells.append((prof, cell, cv))

    def _on_avatar_picked(self, profile: dict):
        self.selected_avatar = profile
        self.student_avatars[self.active_student] = profile
        t = self.tm.get_theme()

        if hasattr(self, "av_preview_canvas") and self.av_preview_canvas.winfo_exists():
            self.av_preview_canvas.delete("all")
            draw_profile_avatar(self.av_preview_canvas, 31, 31, 27, self.selected_avatar, is_selected=True, accent_color=t["accent"])

        for prof, cell, cv in getattr(self, "_avatar_cells", []):
            is_sel = prof["id"] == self.selected_avatar["id"]
            c_bg = t["bg_hover"] if is_sel else t["bg_card_inner"]
            cell.configure(
                fg_color=c_bg,
                border_width=2 if is_sel else 1,
                border_color=t["accent"] if is_sel else t["border"],
            )
            cv.configure(bg=c_bg)
            cv.delete("all")
            draw_profile_avatar(cv, 27, 27, 23, prof, is_selected=is_sel, accent_color=t["accent"])

        self.sound.play_tick()

    # =========================================================================
    # EKRAN 3: YARIŞMA SAHNESİ (MODERN TELEMETRİ + İLERLEME ÇUBUĞU + A/B/C/D BUTONLARI)
    # =========================================================================
    def _start_gameplay_stage(self):
        self._stop_timers()
        self.current_stage = "playing"
        self.student_avatars[self.active_student] = self.selected_avatar
        t = self.tm.get_theme()

        if len(self.deck) < 10:
            custom_raw = self.dm.get_custom_vocabulary()
            only_custom = bool(self.dm.get_setting("vocab_only_custom", False))
            self.deck = get_questions_for_selection(
                grade=self.selected_grade,
                unit=self.selected_unit,
                mode=self.selected_mode,
                custom_words=custom_raw,
                only_custom=only_custom,
            )
            self.total_questions = len(self.deck)
            self.question_index = 0

        self.correct_count = 0
        self.wrong_count = 0
        self.round_score = 0
        self.time_left = self.selected_duration
        self.is_running = True
        self.is_paused = False
        self.answering_locked = False

        for ch in self.stage_col.winfo_children():
            ch.destroy()

        # 1) ALT 2x2 BÜYÜK CEVAP KARTLARI (Önce side="bottom" olarak sabitlenir)
        self.options_frame = ctk.CTkFrame(self.stage_col, fg_color="transparent")
        self.options_frame.pack(side="bottom", fill="x", padx=0, pady=(2, 2))
        self.options_frame.grid_columnconfigure((0, 1), weight=1, uniform="opt_col")
        self.options_frame.grid_rowconfigure((0, 1), weight=1)

        self.option_buttons = []
        for idx in range(4):
            btn = ctk.CTkButton(
                self.options_frame,
                text="",
                height=74,
                corner_radius=12,
                font=font(16, bold=True),
                border_width=1.5,
                command=lambda i=idx: self._on_option_clicked(i),
                **resolve(BTN_CARD, t),
            )
            btn.grid(row=idx // 2, column=idx % 2, padx=5, pady=5, sticky="nsew")
            self.option_buttons.append(btn)

        # 2) ÜST DURUM & SAYAÇ ÇUBUĞU
        top_hud = self.styled(
            ctk.CTkFrame(self.stage_col, corner_radius=12, border_width=1), CARD
        )
        top_hud.pack(side="top", fill="x", padx=2, pady=(0, 8))

        hud_in = ctk.CTkFrame(top_hud, fg_color="transparent")
        hud_in.pack(fill="x", padx=12, pady=(8, 6))

        # Sol: Öğrenci Avatarı + Adı + Bitir
        left_p = ctk.CTkFrame(hud_in, fg_color="transparent")
        left_p.pack(side="left")

        av_cv = tk.Canvas(left_p, width=42, height=42, bg=t["bg_card"], highlightthickness=0)
        av_cv.pack(side="left", padx=(0, 8))
        draw_profile_avatar(av_cv, 21, 21, 19, self.selected_avatar, accent_color=t["accent"])

        name_stack = ctk.CTkFrame(left_p, fg_color="transparent")
        name_stack.pack(side="left", padx=(0, 10))
        ctk.CTkLabel(
            name_stack, text=self.active_student, font=font(13, bold=True), text_color=t["text_primary"], anchor="w"
        ).pack(anchor="w")
        self.lbl_q_counter = ctk.CTkLabel(
            name_stack, text=f"Soru 1 / {self.total_questions}", font=mono_font(10, bold=True), text_color=t["text_secondary"], anchor="w"
        )
        self.lbl_q_counter.pack(anchor="w")

        ctk.CTkButton(
            left_p,
            text="Bitir",
            width=54,
            height=30,
            corner_radius=8,
            font=font(11, bold=True),
            **resolve(BTN_DANGER_SOFT, t),
            command=self._finish_round,
        ).pack(side="left")

        # Orta: Kronometre Kapsülü
        mid_p = ctk.CTkFrame(hud_in, fg_color="transparent")
        mid_p.pack(side="left", expand=True)

        t_str = f"00:{self.time_left:02d}" if self.is_timed else "SÜRESİZ"
        self.lbl_timer = ctk.CTkLabel(
            mid_p,
            text=t_str,
            font=mono_font(24, bold=True),
            text_color=t["accent"],
            fg_color=t["bg_card_inner"],
            corner_radius=10,
            width=116,
            height=38,
        )
        self.lbl_timer.pack(side="left", padx=6)

        self.btn_pause = ctk.CTkButton(
            mid_p,
            text="II",
            width=36,
            height=34,
            corner_radius=8,
            font=mono_font(12, bold=True),
            border_width=1,
            **resolve(BTN_INNER, t),
            command=self._toggle_pause,
        )
        self.btn_pause.pack(side="left", padx=(2, 0))

        # Sağ: Doğru / Yanlış / Puan Rozetleri
        right_p = ctk.CTkFrame(hud_in, fg_color="transparent")
        right_p.pack(side="right")

        self.lbl_correct = ctk.CTkLabel(
            right_p, text="0 D", font=mono_font(13, bold=True),
            fg_color=t["success_bg"], text_color=t["success_text"],
            corner_radius=8, width=54, height=30,
        )
        self.lbl_correct.pack(side="left", padx=3)

        self.lbl_wrong = ctk.CTkLabel(
            right_p, text="0 Y", font=mono_font(13, bold=True),
            fg_color=t["danger_bg"], text_color=t["danger_text"],
            corner_radius=8, width=54, height=30,
        )
        self.lbl_wrong.pack(side="left", padx=3)

        self.lbl_score = ctk.CTkLabel(
            right_p, text="0 P", font=mono_font(14, bold=True),
            fg_color=t["accent"], text_color=t["accent_text"],
            corner_radius=8, width=64, height=30,
        )
        self.lbl_score.pack(side="left", padx=(3, 0))

        # Görsel Süre Çubuğu
        self.time_progress = ctk.CTkProgressBar(
            top_hud, height=5, corner_radius=3, progress_color=t["accent"]
        )
        self.time_progress.pack(fill="x", padx=12, pady=(0, 8))
        self.time_progress.set(1.0)

        # 3) ORTA SORU SAHNESİ KARTI
        self.question_card = self.styled(
            ctk.CTkFrame(self.stage_col, corner_radius=14, border_width=1), CARD
        )
        self.question_card.pack(side="top", fill="both", expand=True, padx=2, pady=(0, 8))

        self.unit_chip = ctk.CTkLabel(
            self.question_card,
            text=f"  {self.selected_grade}. Sınıf  •  {self.selected_unit}  •  {self.selected_mode}  ",
            font=font(11, bold=True),
            fg_color=t["bg_card_inner"],
            text_color=t["text_secondary"],
            corner_radius=8,
            height=28,
        )
        self.unit_chip.pack(pady=(16, 4))

        self.word_label = ctk.CTkLabel(
            self.question_card,
            text="",
            font=font(40, bold=True),
            text_color=t["text_primary"],
            wraplength=560,
            justify="center",
        )
        self.word_label.pack(expand=True, pady=(4, 4))

        self.feedback_label = ctk.CTkLabel(
            self.question_card,
            text="Doğru anlamı seçin (+10 / -1)",
            font=font(12, bold=True),
            text_color=t["text_muted"],
        )
        self.feedback_label.pack(pady=(0, 14))

        self.sound.play_reveal()
        self._load_next_question()

        if self.is_timed:
            self._timer_id = self.after(1000, self._timer_tick)

    def _load_next_question(self):
        if not self.is_running:
            return

        self.answering_locked = False
        t = self.tm.get_theme()

        if not self.deck:
            self._finish_round()
            return

        self.current_q = self.deck.pop(0)
        self.question_index += 1

        en_word = self.current_q["word"]
        f_size = 42 if len(en_word) < 18 else (30 if len(en_word) < 36 else 22)
        self.word_label.configure(text=en_word, font=font(f_size, bold=True), text_color=t["text_primary"])
        self.feedback_label.configure(text="Doğru anlamı seçin (+10 / -1)", text_color=t["text_muted"])
        self.lbl_q_counter.configure(text=f"Soru {self.question_index} / {self.total_questions}")

        self.current_correct = self.current_q["options"][0]
        opts = list(self.current_q["options"])
        random.shuffle(opts)
        self.shuffled_options = opts

        btn_style = resolve(BTN_CARD, t)
        for idx, btn in enumerate(self.option_buttons):
            tr_txt = f"{OPTION_KEYS[idx]})  {opts[idx]}"
            bf_size = 16 if len(tr_txt) < 26 else 13
            btn.configure(text=tr_txt, font=font(bf_size, bold=True), state="normal", **btn_style)

    def _on_option_clicked(self, chosen_idx: int):
        if not self.is_running or self.is_paused or self.answering_locked:
            return

        self.answering_locked = True
        t = self.tm.get_theme()
        chosen_text = self.shuffled_options[chosen_idx]
        correct_text = self.current_correct

        if chosen_text == correct_text:
            self.correct_count += 1
            self.round_score += 10
            self.option_buttons[chosen_idx].configure(**resolve(BTN_SUCCESS, t))
            self.feedback_label.configure(text="Doğru! +10 Puan", text_color=t["success"])
            self.sound.play_reveal()
        else:
            self.wrong_count += 1
            self.round_score -= 1
            self.option_buttons[chosen_idx].configure(**resolve(BTN_DANGER, t))
            for idx, opt in enumerate(self.shuffled_options):
                if opt == correct_text:
                    self.option_buttons[idx].configure(**resolve(BTN_SUCCESS, t))
            self.feedback_label.configure(
                text=f"Yanlış (-1 Puan)  •  Doğru: {correct_text}", text_color=t["danger"]
            )
            if hasattr(self.sound, "play_error"):
                self.sound.play_error()
            else:
                self.sound.play_tick()

        self.lbl_correct.configure(text=f"{self.correct_count} D")
        self.lbl_wrong.configure(text=f"{self.wrong_count} Y")
        self.lbl_score.configure(
            text=f"{self.round_score} P",
            fg_color=t["danger"] if self.round_score < 0 else t["accent"],
            text_color="#ffffff" if self.round_score < 0 else t["accent_text"],
        )

        if self._after_next_q:
            self.after_cancel(self._after_next_q)
        self._after_next_q = self.after(360, self._load_next_question)

    def _timer_tick(self):
        if not self.is_running or not self.is_timed:
            return

        if not self.is_paused:
            self.time_left -= 1
            t = self.tm.get_theme()
            if hasattr(self, "lbl_timer") and self.lbl_timer.winfo_exists():
                self.lbl_timer.configure(text=f"00:{max(0, self.time_left):02d}")
                if hasattr(self, "time_progress") and self.time_progress.winfo_exists():
                    self.time_progress.set(max(0.0, self.time_left / float(self.selected_duration)))
                if self.time_left <= 5:
                    self.lbl_timer.configure(text_color=t["danger"])
                    self.time_progress.configure(progress_color=t["danger"])
                    self.sound.play_tick()
                elif self.time_left <= 10:
                    self.lbl_timer.configure(text_color="#f59e0b")
                    self.time_progress.configure(progress_color="#f59e0b")

            if self.time_left <= 0:
                self._finish_round()
                return

        self._timer_id = self.after(1000, self._timer_tick)

    def _toggle_pause(self):
        if not self.is_running:
            return
        self.is_paused = not self.is_paused
        t = self.tm.get_theme()
        if self.is_paused:
            self.btn_pause.configure(text="▶")
            self.word_label.configure(text="Duraklatıldı", text_color=t["accent"])
            for btn in self.option_buttons:
                btn.configure(state="disabled")
        else:
            self.btn_pause.configure(text="II")
            if self.current_q:
                self.word_label.configure(text=self.current_q["word"], text_color=t["text_primary"])
            for btn in self.option_buttons:
                btn.configure(state="normal")
        self.sound.play_tick()

    # =========================================================================
    # EKRAN 4: TUR SONU KARTI (TEBRİKLER + 3 İSTATİSTİK KUTUSU + SIRADAKİ ÖĞRENCİ)
    # =========================================================================
    def _finish_round(self):
        self._stop_timers()
        self.is_running = False
        self.is_paused = False
        self.current_stage = "result"
        t = self.tm.get_theme()

        cname = self.dm.get_active_class()
        if self.active_student and cname:
            self.dm.mark_vocab_competed(self.active_student, cname)
            if not self._get_remaining_uncompeted_students(cname):
                self.dm.reset_vocab_competed(cname)

        if self.active_student:
            self.leaderboard_records.append({
                "student": self.active_student,
                "score": self.round_score,
                "correct": self.correct_count,
                "wrong": self.wrong_count,
                "avatar": self.selected_avatar,
                "grade": self.selected_grade,
            })
            self.leaderboard_records.sort(key=lambda r: (r["score"], r["correct"], -r["wrong"]), reverse=True)
            self._render_leaderboard()

        self.sound.play_complete_fanfare()

        for ch in self.stage_col.winfo_children():
            ch.destroy()

        card = self.styled(
            ctk.CTkFrame(self.stage_col, corner_radius=14, border_width=1), CARD
        )
        card.pack(fill="both", expand=True, padx=2, pady=2)

        bot_bar = ctk.CTkFrame(card, fg_color="transparent")
        bot_bar.pack(side="bottom", fill="x", padx=22, pady=(4, 16))

        ctk.CTkButton(
            bot_bar,
            text="Sıradaki Öğrenci",
            height=46,
            corner_radius=12,
            font=font(15, bold=True),
            **resolve(BTN_SUCCESS, t),
            command=self._on_next_student_clicked,
        ).pack(side="left", fill="x", expand=True, padx=(0, 8))

        ctk.CTkButton(
            bot_bar,
            text="Ayarlar",
            width=110,
            height=46,
            corner_radius=12,
            font=font(13, bold=True),
            border_width=1,
            **resolve(BTN_INNER, t),
            command=self._show_setup_stage,
        ).pack(side="right")

        mid_box = ctk.CTkFrame(card, fg_color="transparent")
        mid_box.pack(side="top", fill="both", expand=True, padx=24, pady=12)

        av_cv = tk.Canvas(mid_box, width=88, height=88, bg=t["bg_card"], highlightthickness=0)
        av_cv.pack(pady=(12, 6))
        draw_profile_avatar(av_cv, 44, 44, 39, self.selected_avatar, is_selected=True, accent_color=t["accent"])

        ctk.CTkLabel(
            mid_box,
            text=self.active_student,
            font=font(19, bold=True),
            text_color=t["text_primary"],
        ).pack(pady=(0, 2))

        ctk.CTkLabel(
            mid_box,
            text=f"{self.round_score} Puan",
            font=mono_font(56, bold=True),
            text_color=t["accent"] if self.round_score >= 0 else t["danger"],
        ).pack(pady=(2, 14))

        # 3 İstatistik Kartı
        stats_row = ctk.CTkFrame(mid_box, fg_color="transparent")
        stats_row.pack(fill="x", padx=20, pady=4)
        stats_row.grid_columnconfigure((0, 1, 2), weight=1, uniform="res_stat")

        total_ans = self.correct_count + self.wrong_count
        acc_pct = int(round((self.correct_count / float(total_ans)) * 100)) if total_ans > 0 else 0

        for idx, (lbl_title, val_txt, val_col) in enumerate([
            ("Doğru (+10)", str(self.correct_count), t["success"]),
            ("Yanlış (-1)", str(self.wrong_count), t["danger"]),
            ("Başarı", f"%{acc_pct}", t["accent"]),
        ]):
            sc = ctk.CTkFrame(
                stats_row, fg_color=t["bg_card_inner"], corner_radius=10, border_width=1, border_color=t["border"]
            )
            sc.grid(row=0, column=idx, padx=5, sticky="nsew")
            ctk.CTkLabel(sc, text=val_txt, font=mono_font(22, bold=True), text_color=val_col).pack(pady=(10, 2))
            ctk.CTkLabel(sc, text=lbl_title, font=font(11, bold=True), text_color=t["text_secondary"]).pack(pady=(0, 10))

    def _on_next_student_clicked(self):
        if len(self.deck) < 15:
            custom_raw = self.dm.get_custom_vocabulary()
            only_custom = bool(self.dm.get_setting("vocab_only_custom", False))
            self.deck = get_questions_for_selection(
                grade=self.selected_grade,
                unit=self.selected_unit,
                mode=self.selected_mode,
                custom_words=custom_raw,
                only_custom=only_custom,
            )
            self.total_questions = len(self.deck)
            self.question_index = 0
        if self._pick_random_student_auto_cycle():
            self.sound.play_reveal()
            self._show_avatar_stage()

    # =========================================================================
    # PUAN TABLOSU & YARDIMCI METOTLAR
    # =========================================================================
    def _render_leaderboard(self):
        if not hasattr(self, "lb_scroll"):
            return
        for child in self.lb_scroll.winfo_children():
            child.destroy()

        t = self.tm.get_theme()
        cname = self.dm.get_active_class()
        rem_cnt = len(self._get_remaining_uncompeted_students(cname))
        tot_cnt = len(self._get_class_valid_students(cname))
        if hasattr(self, "lb_pill_box") and self.lb_pill_box.winfo_exists():
            self.lb_pill_box.configure(fg_color=t["bg_card_inner"], border_color=t["border"])
        self.lb_subtitle.configure(
            text=f"{cname or 'Sınıf Yok'}  •  Kalan: {rem_cnt}/{tot_cnt}",
            text_color=t["text_secondary"],
        )

        if not self.leaderboard_records:
            ctk.CTkLabel(
                self.lb_scroll,
                text="Henüz yarışma kaydı yok.",
                font=font(11),
                text_color=t["text_muted"],
                justify="center",
            ).pack(pady=32)
            return

        medal_colors = {
            0: ("#f59e0b", "#111111"),  # Altın
            1: ("#94a3b8", "#111111"),  # Gümüş
            2: ("#d97706", "#ffffff"),  # Bronz
        }

        for idx, rec in enumerate(self.leaderboard_records):
            is_top = idx == 0
            row_card = ctk.CTkFrame(
                self.lb_scroll,
                fg_color=t["bg_card_inner"],
                corner_radius=10,
                border_width=1.5 if is_top else 1,
                border_color=t["accent"] if is_top else t["border"],
            )
            row_card.pack(fill="x", pady=3)

            inner = ctk.CTkFrame(row_card, fg_color="transparent")
            inner.pack(fill="x", padx=8, pady=6)

            r_bg, r_fg = medal_colors.get(idx, (t["bg_card"], t["text_secondary"]))
            rank_lbl = ctk.CTkLabel(
                inner,
                text=str(idx + 1),
                width=26,
                height=26,
                corner_radius=6,
                fg_color=r_bg,
                text_color=r_fg,
                font=mono_font(12, bold=True),
            )
            rank_lbl.pack(side="left", padx=(0, 6))

            av_cv = tk.Canvas(inner, width=36, height=36, bg=t["bg_card_inner"], highlightthickness=0)
            av_cv.pack(side="left", padx=(0, 8))
            draw_profile_avatar(av_cv, 18, 18, 16, rec.get("avatar", AVATAR_PROFILES[0]), accent_color=t["accent"])

            name_col = ctk.CTkFrame(inner, fg_color="transparent")
            name_col.pack(side="left", fill="x", expand=True)

            ctk.CTkLabel(
                name_col,
                text=rec["student"],
                font=font(12, bold=True),
                text_color=t["text_primary"],
                anchor="w",
            ).pack(anchor="w")

            ctk.CTkLabel(
                name_col,
                text=f"D: {rec['correct']}  Y: {rec['wrong']}",
                font=mono_font(10),
                text_color=t["text_secondary"],
                anchor="w",
            ).pack(anchor="w")

            score_val = rec["score"]
            score_color = t["danger"] if score_val < 0 else (t["accent"] if is_top else t["text_primary"])
            ctk.CTkLabel(
                inner,
                text=f"{score_val}",
                font=mono_font(16, bold=True),
                text_color=score_color,
            ).pack(side="right", padx=(4, 2))

    def _reset_leaderboard_and_cycle(self):
        cname = self.dm.get_active_class()
        if messagebox.askyesno("Sıfırla", "Liderlik tablosu ve öğrenci kura sırası sıfırlansın mı?"):
            self.leaderboard_records.clear()
            if cname:
                self.dm.reset_vocab_competed(cname)
            self._render_leaderboard()
            if self.current_stage == "setup":
                self._show_setup_stage()
            self.sound.play_tick()

    def _stop_timers(self):
        self.is_running = False
        for attr in ("_timer_id", "_after_next_q"):
            tid = getattr(self, attr, None)
            if tid:
                try:
                    self.after_cancel(tid)
                except Exception:
                    pass
                setattr(self, attr, None)

    def _get_custom_words_btn_text(self):
        cnt = len(self.dm.get_custom_vocabulary())
        return f"Özel Kelime ({cnt})" if cnt > 0 else "Özel Kelime"

    def refresh_class_and_students(self):
        self._render_leaderboard()
        if self.current_stage == "setup":
            self._show_setup_stage()

    def apply_theme(self):
        try:
            super().apply_theme()
            self._render_leaderboard()
            if self.current_stage == "setup":
                self._show_setup_stage()
            elif self.current_stage == "avatar":
                self._show_avatar_stage()
        except Exception:
            pass

    # =========================================================================
    # ÖĞRETMEN ÖZEL KELİME HAVUZU MODALI
    # =========================================================================
    def _open_custom_words_modal(self):
        t = self.tm.get_theme()
        modal = ctk.CTkToplevel(self)
        modal.title("Özel Kelime Havuzu")
        modal.geometry("540x540")
        modal.minsize(480, 460)
        modal.transient(self.winfo_toplevel())
        modal.grab_set()
        try:
            modal.configure(fg_color=t["bg_main"])
        except Exception:
            pass

        add_card = self.styled(ctk.CTkFrame(modal, corner_radius=10, border_width=1), CARD)
        add_card.pack(fill="x", padx=12, pady=(12, 6))

        inputs_row = ctk.CTkFrame(add_card, fg_color="transparent")
        inputs_row.pack(fill="x", padx=10, pady=(10, 6))

        word_entry = self.styled(
            ctk.CTkEntry(inputs_row, placeholder_text="İngilizce Kelime (Örn: Utilize)", height=34, font=font(12)), ENTRY
        )
        word_entry.pack(side="left", fill="x", expand=True, padx=(0, 6))

        correct_entry = self.styled(
            ctk.CTkEntry(inputs_row, placeholder_text="Türkçe Karşılığı (Örn: Yararlanmak)", height=34, font=font(12)), ENTRY
        )
        correct_entry.pack(side="left", fill="x", expand=True, padx=(0, 6))

        for ent in (word_entry, correct_entry):
            ent.bind("<Control-v>", lambda _e, w=ent: paste_into_widget(w))
            ent.bind("<Control-V>", lambda _e, w=ent: paste_into_widget(w))

        status_lbl = self.styled(ctk.CTkLabel(add_card, text="", font=font(11, bold=True)), TEXT_ACCENT)
        status_lbl.pack(anchor="w", padx=12, pady=(0, 6))

        opt_row = ctk.CTkFrame(modal, fg_color="transparent")
        opt_row.pack(fill="x", padx=14, pady=(0, 6))

        only_custom_var = ctk.BooleanVar(value=bool(self.dm.get_setting("vocab_only_custom", False)))

        def on_toggle_only_custom():
            self.dm.set_setting("vocab_only_custom", bool(only_custom_var.get()))
            self.sound.play_tick()

        ctk.CTkCheckBox(
            opt_row,
            text="Sadece eklediğim kelimeleri sor",
            variable=only_custom_var,
            command=on_toggle_only_custom,
            font=font(11, bold=True),
            text_color=t["text_primary"],
            fg_color=t["accent"],
            hover_color=t["accent_hover"],
        ).pack(side="left")

        count_lbl = self.styled(ctk.CTkLabel(opt_row, text="0 Kelime", font=mono_font(11, bold=True)), TEXT_ACCENT)
        count_lbl.pack(side="right")

        list_scroll = self.styled(ctk.CTkScrollableFrame(modal, corner_radius=10), fg_color="bg_card")
        list_scroll.pack(fill="both", expand=True, padx=12, pady=(0, 8))

        def refresh_words_list():
            for ch in list_scroll.winfo_children():
                ch.destroy()
            words = self.dm.get_custom_vocabulary()
            count_lbl.configure(text=f"{len(words)} Kelime")
            if self.current_stage == "setup":
                self._show_setup_stage()

            if not words:
                ctk.CTkLabel(
                    list_scroll,
                    text="Henüz özel kelime eklenmedi.",
                    font=font(11),
                    text_color=t["text_secondary"],
                ).pack(pady=36)
                return

            for idx, item in enumerate(reversed(words)):
                w_text = item.get("word", "")
                c_text = item.get("correct", "")
                row = ctk.CTkFrame(list_scroll, fg_color=t["bg_card_inner"], corner_radius=7)
                row.pack(fill="x", padx=6, pady=2.5)

                ctk.CTkLabel(
                    row, text=f"{len(words) - idx}. {w_text}", font=font(12, bold=True),
                    text_color=t["text_primary"], anchor="w",
                ).pack(side="left", padx=(10, 6), pady=6)

                ctk.CTkLabel(
                    row, text=f"→  {c_text}", font=font(11), text_color=t["accent"], anchor="w",
                ).pack(side="left", fill="x", expand=True, padx=4, pady=6)

                ctk.CTkButton(
                    row, text="Sil", width=48, height=24, corner_radius=5, font=font(10, bold=True),
                    **resolve(BTN_DANGER_SOFT, t), command=lambda target_w=w_text: on_delete_word(target_w),
                ).pack(side="right", padx=8, pady=5)

        def on_add_single(_event=None):
            w_val = word_entry.get().strip()
            c_val = correct_entry.get().strip()
            ok, msg = self.dm.add_custom_word(w_val, c_val)
            if not ok:
                status_lbl.configure(text=msg, text_color=t["danger"])
                return
            word_entry.delete(0, "end")
            correct_entry.delete(0, "end")
            word_entry.focus_set()
            status_lbl.configure(text=msg, text_color=t["success"])
            self.sound.play_tick()
            refresh_words_list()

        def on_delete_word(target_w):
            self.dm.remove_custom_word(target_w)
            self.sound.play_tick()
            refresh_words_list()

        ctk.CTkButton(
            inputs_row, text="Ekle", width=72, height=34, font=font(12, bold=True),
            **resolve(BTN_ACCENT, t), command=on_add_single,
        ).pack(side="left")

        word_entry.bind("<Return>", lambda _e: correct_entry.focus_set())
        correct_entry.bind("<Return>", on_add_single)

        bottom_bar = ctk.CTkFrame(modal, fg_color="transparent")
        bottom_bar.pack(fill="x", padx=12, pady=(0, 12))

        ctk.CTkButton(
            bottom_bar, text="Kapat", width=110, height=34, font=font(11, bold=True),
            **resolve(BTN_ACCENT, t), command=modal.destroy,
        ).pack(side="right")

        refresh_words_list()
