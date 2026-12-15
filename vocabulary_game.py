# -*- coding: utf-8 -*-
import random
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk

from vocabulary_data import (
    get_units_for_grade,
    get_questions_for_selection,
)
from theme_manager import log_exception
from ui_kit import (
    ThemedMixin, font, paste_into_widget, button, ellipsize, resolve,
    BTN_SECONDARY, BTN_QUIET, BTN_SELECTED, CARD, ENTRY, OPTION_MENU,
    TEXT_PRIMARY, TEXT_SECONDARY, RADIUS_BUTTON, RADIUS_CARD, ROW_HEIGHT,
)

OPTION_KEYS = ("A", "B", "C", "D")

# 24 Adet İsimsiz, Sıcak ve Kaliteli Vektörel Profil Fotoğrafı
# Puanlama: 4 şıkta rastgele tıklamanın beklenen puanı ~0 olsun diye yanlış cevap -3
# (0.25 * 10 - 0.75 * 3 = +0.25). Eski -1 cezası hızlı/rastgele tıklamayı ödüllendiriyordu.
SCORE_CORRECT = 10
SCORE_WRONG_PENALTY = 3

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


MODE_LABELS = {"KELİME": "Kelime", "KALIP": "Kalıp"}


class VocabularyGameFrame(ThemedMixin, ctk.CTkFrame):
    """
    Novaboard - Kelime yarışması (2-12. sınıf MEB üniteleri).
    Ekranlar: kurulum -> öğrenci ve avatar -> oyun -> sonuç. Sağda sınıfın liderlik tablosu.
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
        self._leaderboard_class = None

        self._setup_layout()
        self.refresh_class_and_students()
        self.tm.register_callback(self.apply_theme)

    # =========================================================================
    # YERLEŞİM: SOLDA SAHNE, SAĞDA LİDERLİK TABLOSU
    # =========================================================================
    def _setup_layout(self):
        # Sağ sütun önce yerleşir; yoksa genişleyen sahne onu sıkıştırır
        self.right_col = self.styled(
            ctk.CTkFrame(self, width=260, corner_radius=RADIUS_CARD, border_width=1), CARD
        )
        self.right_col.pack(side="right", fill="y")
        self.right_col.pack_propagate(False)

        self.stage_col = ctk.CTkFrame(self, fg_color="transparent")
        self.stage_col.pack(side="left", fill="both", expand=True, padx=(0, 12))

        self._setup_right_leaderboard()
        self._show_setup_stage()

    def _setup_right_leaderboard(self):
        header_frame = ctk.CTkFrame(self.right_col, fg_color="transparent")
        header_frame.pack(fill="x", padx=16, pady=(16, 0))

        self.styled(
            ctk.CTkLabel(header_frame, text="Liderlik tablosu", font=font(16, bold=True)), TEXT_PRIMARY
        ).pack(side="left")

        self.btn_reset_lb = self.styled(
            button(header_frame, "Sıfırla", kind="quiet", width=64, height=32, font=font(13),
                   command=self._reset_leaderboard_and_cycle),
            BTN_QUIET,
        )
        self.btn_reset_lb.pack(side="right")

        self.lb_subtitle = self.styled(
            ctk.CTkLabel(self.right_col, text="", font=font(13), anchor="w"), TEXT_SECONDARY
        )
        self.lb_subtitle.pack(fill="x", padx=16, pady=(0, 8))

        self.lb_scroll = self.styled(
            ctk.CTkScrollableFrame(self.right_col, corner_radius=0),
            fg_color="bg_card", scrollbar_button_color="border", scrollbar_button_hover_color="text_muted",
        )
        self.lb_scroll.pack(fill="both", expand=True, padx=8, pady=(0, 12))

        self._render_leaderboard()

    # =========================================================================
    # RASTGELE ÖĞRENCİ SEÇİMİ (tur bitince kendiliğinden yenilenir)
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
                "Sınıfta öğrenci yok",
                "Önce Sınıf listesi sekmesinden öğrenci ekleyin.",
            )
            return False

        remaining = self._get_remaining_uncompeted_students(cname)
        if not remaining:
            self.dm.reset_vocab_competed(cname)
            remaining = self._get_class_valid_students(cname)

        pool = [s for s in remaining if s != self.active_student] if len(remaining) > 1 else remaining
        chosen = random.choice(pool)
        self.active_student = chosen
        # Seçilen (veya 'Başka öğrenci' ile pas geçilen) öğrenci tur bitene kadar tekrar çıkmasın
        self.dm.mark_vocab_competed(chosen, cname)
        self.selected_avatar = self.student_avatars.get(
            self.active_student, random.choice(AVATAR_PROFILES)
        )
        self._render_leaderboard()
        return True

    def _build_fresh_deck(self):
        custom_raw = self.dm.get_custom_vocabulary()
        only_custom = bool(self.dm.get_setting("vocab_only_custom", False))
        deck = get_questions_for_selection(
            grade=self.selected_grade,
            unit=self.selected_unit,
            mode=self.selected_mode,
            custom_words=custom_raw,
            only_custom=only_custom,
        )
        # Deste zaten karıştırılmış gelir: önce seçilen ünitenin kelimeleri, sonra tekrar soruları.
        # Burada yeniden karıştırmak ünite önceliğini bozar.
        return deck

    @staticmethod
    def pool_summary(questions):
        """Kurulum ekranındaki soru havuzu cümlesi."""
        own = sum(1 for q in questions if q.get("own"))
        review = len(questions) - own
        if review <= 0:
            return f"Bu ünitede {own} soru var."
        return f"Önce bu ünitenin {own} sorusu, ardından {review} tekrar sorusu gelir."

    # =========================================================================
    # EKRAN 1: KURULUM (numaralı üç adım)
    # =========================================================================
    def _show_setup_stage(self):
        self._stop_timers()
        self.current_stage = "setup"
        t = self.tm.get_theme()

        for ch in self.stage_col.winfo_children():
            ch.destroy()

        # Başlık satırı
        top_row = ctk.CTkFrame(self.stage_col, fg_color="transparent")
        top_row.pack(side="top", fill="x", pady=(0, 10))

        cname = self.dm.get_active_class() or "Sınıf seçilmedi"
        rem_cnt = len(self._get_remaining_uncompeted_students())
        tot_cnt = len(self._get_class_valid_students())

        title_col = ctk.CTkFrame(top_row, fg_color="transparent")
        title_col.pack(side="left")
        ctk.CTkLabel(title_col, text="Kelime yarışması", font=font(20, weight="extrabold"),
                     text_color=t["text_primary"], anchor="w").pack(anchor="w")
        ctk.CTkLabel(title_col, text=f"{ellipsize(cname, 20)}  ·  sırada {rem_cnt}/{tot_cnt} öğrenci",
                     font=font(14), text_color=t["text_secondary"], anchor="w").pack(anchor="w")

        button(top_row, self._get_custom_words_btn_text(), command=self._open_custom_words_modal,
               theme_manager=self.tm, height=40).pack(side="right")

        # Alt satır: puan kuralı ve ana buton
        bot_row = ctk.CTkFrame(self.stage_col, fg_color="transparent")
        bot_row.pack(side="bottom", fill="x", pady=(12, 0))
        ctk.CTkLabel(bot_row, text=f"Doğru cevap +{SCORE_CORRECT}  ·  Yanlış cevap −{SCORE_WRONG_PENALTY}",
                     font=font(14), text_color=t["text_secondary"]).pack(side="left")
        button(bot_row, "Öğrenci seç", kind="primary", command=self._confirm_setup_and_pick_student,
               theme_manager=self.tm, width=170).pack(side="right")

        # Adımlar kartı
        card = ctk.CTkFrame(self.stage_col, fg_color=t["bg_card"], corner_radius=RADIUS_CARD, border_width=1,
                            border_color=t["border"])
        card.pack(side="top", fill="both", expand=True)

        def step(number, title, first=False):
            if not first:
                ctk.CTkFrame(card, height=1, corner_radius=0, fg_color=t["border"]).pack(fill="x", padx=20)
            row = ctk.CTkFrame(card, fg_color="transparent")
            row.pack(fill="x", padx=20, pady=16)
            # grid minsize CTk ölçeğiyle büyümez; akıllı tahta ölçeğinde başlık menüye değmesin
            row.grid_columnconfigure(0, minsize=row._apply_widget_scaling(160))
            row.grid_columnconfigure(1, weight=1)
            head = ctk.CTkFrame(row, fg_color="transparent")
            head.grid(row=0, column=0, sticky="nw", pady=(6, 0))
            ctk.CTkLabel(head, text=str(number), width=28, height=28, corner_radius=14, fg_color=t["accent"],
                         text_color=t["accent_text"], font=font(13, bold=True)).pack(side="left")
            ctk.CTkLabel(head, text=title, font=font(15, bold=True), text_color=t["text_primary"],
                         anchor="w").pack(side="left", padx=(10, 0))
            body = ctk.CTkFrame(row, fg_color="transparent")
            body.grid(row=0, column=1, sticky="ew")
            return body

        # 1. Sınıf ve ünite
        body = step(1, "Sınıf ve ünite", first=True)
        menus = ctk.CTkFrame(body, fg_color="transparent")
        menus.pack(fill="x")
        grades = [f"{g}. sınıf" for g in range(2, 13)]
        self.grade_menu = ctk.CTkOptionMenu(
            menus, values=grades, width=120, height=40, corner_radius=RADIUS_BUTTON, font=font(14),
            dropdown_font=font(14), command=self._on_grade_changed, **resolve(OPTION_MENU, t),
        )
        self.grade_menu.set(f"{self.selected_grade}. sınıf")
        self.grade_menu.pack(side="left")

        units = get_units_for_grade(self.selected_grade)
        if self.selected_unit not in units:
            self.selected_unit = units[0]
        self.unit_menu = ctk.CTkOptionMenu(
            body, values=units, width=160, height=40, corner_radius=RADIUS_BUTTON, font=font(14),
            dropdown_font=font(14), command=self._on_unit_changed, **resolve(OPTION_MENU, t),
        )
        self.unit_menu.set(self.selected_unit)
        # Ünite adları uzun olabilir: kendi satırında, tam genişlikte
        self.unit_menu.pack(fill="x", pady=(8, 0))

        self.setup_pool_badge = ctk.CTkLabel(body, text="", font=font(13), text_color=t["text_secondary"],
                                             anchor="w", justify="left", wraplength=300)
        self.setup_pool_badge.pack(fill="x", pady=(8, 0))

        def _rewrap(event, lbl=self.setup_pool_badge):
            # Satır kırma genişliği kutunun gerçek genişliğine uyar (akıllı tahta ölçeğinde taşmasın)
            try:
                lbl.configure(wraplength=max(120, int(event.width / lbl._get_widget_scaling()) - 8))
            except Exception:
                pass

        body.bind("<Configure>", _rewrap, add="+")

        # 2. Soru türü
        body = step(2, "Soru türü")
        mode_btns = ctk.CTkFrame(body, fg_color="transparent")
        mode_btns.pack(fill="x")
        self.btn_word = button(mode_btns, "Kelime", width=110, height=40, command=lambda: self._set_mode("KELİME"))
        self.btn_word.pack(side="left")
        self.btn_phrase = button(mode_btns, "Kalıp", width=110, height=40, command=lambda: self._set_mode("KALIP"))
        self.btn_phrase.pack(side="left", padx=(8, 0))

        # 3. Süre
        body = step(3, "Süre")
        # Tek seçim: süresiz ya da soru başına 30/45/60 saniye (tek satır, akıllı tahta ölçeğinde de sığar)
        self.r_dur = ctk.CTkFrame(body, fg_color="transparent")
        self.r_dur.pack(fill="x")
        self.btn_untimed = button(self.r_dur, "Süresiz", width=86, height=40, command=lambda: self._set_timed(False))
        self.btn_untimed.pack(side="left", padx=(0, 4))
        self.dur_btn_map = {}
        for sec in (30, 45, 60):
            b = button(self.r_dur, f"{sec} sn", width=64, height=40, command=lambda s=sec: self._set_duration(s))
            b.pack(side="left", padx=(0, 4))
            self.dur_btn_map[sec] = b

        self._refresh_setup_button_styles()

    def _on_grade_changed(self, val: str):
        self.selected_grade = str(val).split(".")[0].strip()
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
        self.is_timed = True
        self._refresh_setup_button_styles()
        self.sound.play_tick()

    def _refresh_setup_button_styles(self):
        t = self.tm.get_theme()
        on = resolve(BTN_SELECTED, t)
        on.update(border_width=0)
        off = resolve(BTN_SECONDARY, t)
        off.update(border_width=1)

        self.btn_untimed.configure(**(off if self.is_timed else on))

        if self.selected_grade == "2":
            self.btn_phrase.pack_forget()
        else:
            self.btn_phrase.pack(side="left", padx=(8, 0))

        self.btn_word.configure(**(on if self.selected_mode == "KELİME" else off))
        self.btn_phrase.configure(**(on if self.selected_mode == "KALIP" else off))

        for sec, b in self.dur_btn_map.items():
            b.configure(**(on if self.is_timed and sec == self.selected_duration else off))

        if hasattr(self, "setup_pool_badge") and self.setup_pool_badge.winfo_exists():
            questions = get_questions_for_selection(self.selected_grade, self.selected_unit, self.selected_mode)
            self.setup_pool_badge.configure(text=self.pool_summary(questions))

    def _confirm_setup_and_pick_student(self):
        if self._pick_random_student_auto_cycle():
            self.sound.play_reveal()
            self._show_avatar_stage()

    # =========================================================================
    # EKRAN 2: SEÇİLEN ÖĞRENCİ + PROFİL RESMİ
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

        # Alt satır: ana buton her çözünürlükte görünsün diye önce yerleşir
        bot_bar = ctk.CTkFrame(self.stage_col, fg_color="transparent")
        bot_bar.pack(side="bottom", fill="x", pady=(12, 0))
        button(bot_bar, "Ayarlara dön", kind="quiet", command=self._show_setup_stage,
               theme_manager=self.tm).pack(side="left")
        self.btn_start_after_avatar = button(
            bot_bar, "Yarışmayı başlat", kind="primary", command=self._start_gameplay_stage,
            theme_manager=self.tm, width=200,
        )
        self.btn_start_after_avatar.pack(side="right")

        # Üst: seçilen öğrenci
        head = ctk.CTkFrame(self.stage_col, fg_color=t["bg_card"], corner_radius=RADIUS_CARD, border_width=1,
                            border_color=t["border"])
        head.pack(side="top", fill="x", pady=(0, 12))
        h_in = ctk.CTkFrame(head, fg_color="transparent")
        h_in.pack(fill="x", padx=18, pady=14)

        self.av_preview_canvas = tk.Canvas(h_in, width=78, height=78, bg=t["bg_card"], highlightthickness=0)
        self.av_preview_canvas.pack(side="left", padx=(0, 16))
        draw_profile_avatar(self.av_preview_canvas, 39, 39, 33, self.selected_avatar, is_selected=True,
                            accent_color=t["accent"])

        txt_col = ctk.CTkFrame(h_in, fg_color="transparent")
        txt_col.pack(side="left", fill="x", expand=True)
        cname = self.dm.get_active_class()
        rem_cnt = len(self._get_remaining_uncompeted_students(cname))
        tot_cnt = len(self._get_class_valid_students(cname))
        ctk.CTkLabel(txt_col, text="Sıradaki yarışmacı", font=font(13), text_color=t["text_secondary"],
                     anchor="w").pack(anchor="w")
        ctk.CTkLabel(txt_col, text=ellipsize(self.active_student, 32), font=font(24, weight="extrabold"),
                     text_color=t["text_primary"], anchor="w").pack(anchor="w")
        ctk.CTkLabel(
            txt_col,
            text=f"{self.selected_grade}. sınıf  ·  {self.selected_unit}  ·  sırada {rem_cnt}/{tot_cnt}",
            font=font(13), text_color=t["text_secondary"], anchor="w",
        ).pack(anchor="w", pady=(2, 0))

        button(h_in, "Başka öğrenci", command=self._reroll_random_student, theme_manager=self.tm,
               height=40).pack(side="right")

        ctk.CTkLabel(self.stage_col, text="Bir profil resmi seçin", font=font(15, bold=True),
                     text_color=t["text_primary"], anchor="w").pack(side="top", fill="x", pady=(0, 8))

        # Orta: 24 profil resmi (6x4, boyuta göre büyüyen ızgara)
        grid_frame = ctk.CTkFrame(self.stage_col, fg_color="transparent")
        grid_frame.pack(side="top", fill="both", expand=True)

        cols, rows = 6, 4
        for c in range(cols):
            grid_frame.grid_columnconfigure(c, weight=1, uniform="av_c")
        for r in range(rows):
            grid_frame.grid_rowconfigure(r, weight=1, uniform="av_r")

        self._avatar_cells = []
        for idx, prof in enumerate(AVATAR_PROFILES):
            is_sel = prof["id"] == self.selected_avatar["id"]
            c_bg = t["bg_hover"] if is_sel else t["bg_card"]

            cell = ctk.CTkFrame(
                grid_frame, fg_color=c_bg, corner_radius=RADIUS_CARD,
                border_width=2 if is_sel else 1, border_color=t["accent"] if is_sel else t["border"],
                cursor="hand2",
            )
            cell.grid(row=idx // cols, column=idx % cols, padx=4, pady=4, sticky="nsew")

            init_sz = 68
            cv = tk.Canvas(cell, width=init_sz, height=init_sz, bg=c_bg, highlightthickness=0, cursor="hand2")
            cv.place(relx=0.5, rely=0.5, anchor="center")
            cv._av_size = init_sz
            draw_profile_avatar(cv, init_sz / 2, init_sz / 2, (init_sz / 2) - 5.5, prof, is_selected=is_sel,
                                accent_color=t["accent"])

            def _on_cell_resize(ev, canvas=cv, profile_item=prof):
                target = max(58, min(ev.width - 10, ev.height - 10, 128))
                cur = getattr(canvas, "_av_size", 0)
                if abs(target - cur) < 3:
                    return
                canvas._av_size = target
                canvas.configure(width=target, height=target)
                canvas.delete("all")
                theme = self.tm.get_theme()
                sel_now = profile_item["id"] == self.selected_avatar["id"]
                draw_profile_avatar(
                    canvas, target / 2, target / 2, (target / 2) - 5.5,
                    profile_item, is_selected=sel_now, accent_color=theme["accent"],
                )

            cell.bind("<Configure>", _on_cell_resize)

            for w in (cell, cv):
                w.bind("<Button-1>", lambda _e, p=prof: self._on_avatar_picked(p))
                w.bind("<Double-Button-1>",
                       lambda _e, p=prof: (self._on_avatar_picked(p), self._start_gameplay_stage()))
            self._avatar_cells.append((prof, cell, cv))

    def _on_avatar_picked(self, profile: dict):
        self.selected_avatar = profile
        self.student_avatars[self.active_student] = profile
        t = self.tm.get_theme()

        if hasattr(self, "av_preview_canvas") and self.av_preview_canvas.winfo_exists():
            self.av_preview_canvas.delete("all")
            draw_profile_avatar(self.av_preview_canvas, 39, 39, 33, self.selected_avatar, is_selected=True,
                                accent_color=t["accent"])

        for prof, cell, cv in getattr(self, "_avatar_cells", []):
            is_sel = prof["id"] == self.selected_avatar["id"]
            c_bg = t["bg_hover"] if is_sel else t["bg_card"]
            cell.configure(fg_color=c_bg, border_width=2 if is_sel else 1,
                           border_color=t["accent"] if is_sel else t["border"])
            cv.configure(bg=c_bg)
            cv.delete("all")
            sz = getattr(cv, "_av_size", 68)
            draw_profile_avatar(cv, sz / 2, sz / 2, (sz / 2) - 5.5, prof, is_selected=is_sel,
                                accent_color=t["accent"])

        self.sound.play_tick()

    # =========================================================================
    # EKRAN 3: YARIŞMA
    # =========================================================================
    def _option_style(self, t, state="idle"):
        """Cevap kartı renkleri: idle | correct | wrong."""
        if state == "correct":
            return {"fg_color": t["success_bg"], "hover_color": t["success_bg"], "text_color": t["success_text"],
                    "border_color": t["success"], "border_width": 2}
        if state == "wrong":
            return {"fg_color": t["danger_bg"], "hover_color": t["danger_bg"], "text_color": t["danger_text"],
                    "border_color": t["danger"], "border_width": 2}
        return {"fg_color": t["bg_card"], "hover_color": t["bg_hover"], "text_color": t["text_primary"],
                "border_color": t["border"], "border_width": 1}

    def _start_gameplay_stage(self):
        self._stop_timers()
        self.current_stage = "playing"
        self.student_avatars[self.active_student] = self.selected_avatar
        t = self.tm.get_theme()

        # Her yeni turda ünite havuzu baştan karıştırılır ve soru sayacı sıfırlanır
        self.deck = self._build_fresh_deck()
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

        # 1) Alt: 2x2 cevap kartları
        self.options_frame = ctk.CTkFrame(self.stage_col, fg_color="transparent")
        self.options_frame.pack(side="bottom", fill="x")
        self.options_frame.grid_columnconfigure((0, 1), weight=1, uniform="opt_col")

        self.option_buttons = []
        for idx in range(4):
            btn = ctk.CTkButton(
                self.options_frame, text="", height=76, corner_radius=RADIUS_CARD, font=font(18, bold=True),
                anchor="w", command=lambda i=idx: self._on_option_clicked(i), **self._option_style(t),
            )
            btn.grid(row=idx // 2, column=idx % 2, padx=5, pady=5, sticky="nsew")
            self.option_buttons.append(btn)

        # 2) Üst satır: öğrenci, süre, puan
        top_hud = ctk.CTkFrame(self.stage_col, fg_color="transparent")
        top_hud.pack(side="top", fill="x", pady=(0, 8))

        av_cv = tk.Canvas(top_hud, width=52, height=52, bg=t["bg_main"], highlightthickness=0)
        av_cv.pack(side="left", padx=(0, 10))
        draw_profile_avatar(av_cv, 26, 26, 23, self.selected_avatar, accent_color=t["accent"])
        self._play_avatar_cv = av_cv
        self._option_states = ["idle"] * 4
        self._feedback_key = "text_secondary"

        self.lbl_score = ctk.CTkLabel(top_hud, text="0 puan", font=font(24, weight="extrabold"),
                                      text_color=t["text_primary"])
        self.lbl_score.pack(side="right", padx=(12, 4))

        name_stack = ctk.CTkFrame(top_hud, fg_color="transparent")
        name_stack.pack(side="left", fill="x", expand=True)
        self.lbl_play_name = ctk.CTkLabel(name_stack, text=ellipsize(self.active_student, 30),
                                          font=font(16, bold=True), text_color=t["text_primary"], anchor="w")
        self.lbl_play_name.pack(anchor="w")
        stats = ctk.CTkFrame(name_stack, fg_color="transparent")
        stats.pack(anchor="w")
        self.lbl_q_counter = ctk.CTkLabel(stats, text=f"Soru 1 / {self.total_questions}", font=font(13),
                                          text_color=t["text_secondary"])
        self.lbl_q_counter.pack(side="left")
        self.lbl_correct = ctk.CTkLabel(stats, text="0 doğru", font=font(13, bold=True),
                                        text_color=t["success_text"])
        self.lbl_correct.pack(side="left", padx=(12, 0))
        self.lbl_wrong = ctk.CTkLabel(stats, text="0 yanlış", font=font(13, bold=True),
                                      text_color=t["danger_text"])
        self.lbl_wrong.pack(side="left", padx=(10, 0))

        # İkinci satır: süre çubuğu, kalan saniye, duraklat ve bitir
        time_row = ctk.CTkFrame(self.stage_col, fg_color="transparent")
        time_row.pack(side="top", fill="x", pady=(0, 12))
        button(time_row, "Bitir", kind="quiet", width=70, height=40, command=self._finish_round,
               theme_manager=self.tm).pack(side="right", padx=(6, 0))
        self.btn_pause = button(time_row, "Duraklat", width=100, height=40, command=self._toggle_pause,
                                theme_manager=self.tm)
        self.btn_pause.pack(side="right", padx=(6, 0))
        self.lbl_timer = ctk.CTkLabel(time_row, text=f"0:{self.time_left:02d}" if self.is_timed else "Süresiz",
                                      anchor="e", font=font(22 if self.is_timed else 15, weight="extrabold"),
                                      text_color=t["text_primary"] if self.is_timed else t["text_secondary"])
        self.lbl_timer.pack(side="right", padx=(0, 8))
        self.time_progress = ctk.CTkProgressBar(time_row, height=8, corner_radius=4,
                                                progress_color=t["accent"], fg_color=t["paper_line"])
        if self.is_timed:
            self.time_progress.pack(side="left", fill="x", expand=True, padx=(0, 12))
        self.time_progress.set(1.0)

        # 3) Orta: soru kartı
        self.question_card = self.styled(
            ctk.CTkFrame(self.stage_col, corner_radius=RADIUS_CARD, border_width=1), CARD
        )
        self.question_card.pack(side="top", fill="both", expand=True, pady=(0, 8))

        self.unit_chip = ctk.CTkLabel(
            self.question_card,
            text=f"{self.selected_grade}. sınıf  ·  {self.selected_unit}  ·  "
                 f"{MODE_LABELS.get(self.selected_mode, self.selected_mode)}",
            font=font(13), text_color=t["text_secondary"],
        )
        self.unit_chip.pack(pady=(16, 0))

        self.word_label = ctk.CTkLabel(self.question_card, text="", font=font(56, weight="extrabold"),
                                       text_color=t["text_primary"], wraplength=620, justify="center")
        self.word_label.pack(expand=True, pady=4)

        self.feedback_label = ctk.CTkLabel(self.question_card, text="Doğru anlamı seçin", font=font(15),
                                           text_color=t["text_secondary"])
        self.feedback_label.pack(pady=(0, 16))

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
        f_size = 56 if len(en_word) < 16 else (38 if len(en_word) < 32 else 26)
        self.word_label.configure(text=en_word, font=font(f_size, weight="extrabold"), text_color=t["text_primary"])
        self.feedback_label.configure(text="Doğru anlamı seçin", text_color=t["text_secondary"])
        self.lbl_q_counter.configure(text=f"Soru {self.question_index} / {self.total_questions}")

        self.current_correct = self.current_q["options"][0]
        opts = list(self.current_q["options"])
        random.shuffle(opts)
        self.shuffled_options = opts

        idle = self._option_style(t)
        self._option_states = ["idle"] * 4
        self._feedback_key = "text_secondary"
        for idx, btn in enumerate(self.option_buttons):
            label = f"   {OPTION_KEYS[idx]}    {opts[idx]}"
            bf_size = 18 if len(label) < 24 else (15 if len(label) < 34 else 13)
            btn.configure(text=label, font=font(bf_size, bold=True), state="normal", **idle)

    def _on_option_clicked(self, chosen_idx: int):
        if not self.is_running or self.is_paused or self.answering_locked:
            return

        self.answering_locked = True
        t = self.tm.get_theme()
        chosen_text = self.shuffled_options[chosen_idx]
        correct_text = self.current_correct

        if chosen_text == correct_text:
            self.correct_count += 1
            self.round_score += SCORE_CORRECT
            self.option_buttons[chosen_idx].configure(**self._option_style(t, "correct"))
            self._option_states[chosen_idx] = "correct"
            self._feedback_key = "success_text"
            self.feedback_label.configure(text=f"Doğru, +{SCORE_CORRECT} puan", text_color=t["success_text"])
            self.sound.play_reveal()
        else:
            self.wrong_count += 1
            self.round_score -= SCORE_WRONG_PENALTY
            self.option_buttons[chosen_idx].configure(**self._option_style(t, "wrong"))
            self._option_states[chosen_idx] = "wrong"
            self._feedback_key = "danger_text"
            for idx, opt in enumerate(self.shuffled_options):
                if opt == correct_text:
                    self.option_buttons[idx].configure(**self._option_style(t, "correct"))
                    self._option_states[idx] = "correct"
            self.feedback_label.configure(
                text=f"Yanlış, −{SCORE_WRONG_PENALTY} puan  ·  doğrusu: {correct_text}", text_color=t["danger_text"]
            )
            if hasattr(self.sound, "play_error"):
                self.sound.play_error()
            else:
                self.sound.play_tick()

        self.lbl_correct.configure(text=f"{self.correct_count} doğru")
        self.lbl_wrong.configure(text=f"{self.wrong_count} yanlış")
        self.lbl_score.configure(
            text=f"{self.round_score} puan",
            text_color=t["danger_text"] if self.round_score < 0 else t["text_primary"],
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
                self.lbl_timer.configure(text=f"0:{max(0, self.time_left):02d}")
                if hasattr(self, "time_progress") and self.time_progress.winfo_exists():
                    self.time_progress.set(max(0.0, self.time_left / float(self.selected_duration)))
                if self.time_left <= 5:
                    self.lbl_timer.configure(text_color=t["danger"])
                    self.time_progress.configure(progress_color=t["danger"])
                    self.sound.play_tick()
                elif self.time_left <= 10:
                    self.lbl_timer.configure(text_color=t["badge_exempt_text"])
                    self.time_progress.configure(progress_color=t["dot_exempt"])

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
            self.btn_pause.configure(text="Devam et")
            self.word_label.configure(text="Duraklatıldı", text_color=t["text_secondary"])
            for btn in self.option_buttons:
                btn.configure(state="disabled")
        else:
            self.btn_pause.configure(text="Duraklat")
            if self.current_q:
                self.word_label.configure(text=self.current_q["word"], text_color=t["text_primary"])
            for btn in self.option_buttons:
                btn.configure(state="normal")
        self.sound.play_tick()

    # =========================================================================
    # EKRAN 4: TUR SONUCU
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

        # Tur bittiğinde soru sayacı ve sorulan kelime listesi sıfırlanır
        self.deck = []
        self.question_index = 0
        self.total_questions = 0
        self.current_q = None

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
            if cname:
                self.dm.set_vocab_leaderboard(self.leaderboard_records, cname)
            self._render_leaderboard()

        self.sound.play_complete_fanfare()
        self._render_result()

    def _render_result(self):
        """Tur sonucu ekranını çizer (tema değişince de yeniden çağrılır)."""
        t = self.tm.get_theme()
        for ch in self.stage_col.winfo_children():
            ch.destroy()

        bot_bar = ctk.CTkFrame(self.stage_col, fg_color="transparent")
        bot_bar.pack(side="bottom", fill="x", pady=(12, 0))
        button(bot_bar, "Ayarlara dön", kind="quiet", command=self._show_setup_stage,
               theme_manager=self.tm).pack(side="left")
        button(bot_bar, "Sıradaki öğrenci", kind="primary", command=self._on_next_student_clicked,
               theme_manager=self.tm, width=200).pack(side="right")

        card = self.styled(ctk.CTkFrame(self.stage_col, corner_radius=RADIUS_CARD, border_width=1), CARD)
        card.pack(side="top", fill="both", expand=True)

        mid_box = ctk.CTkFrame(card, fg_color="transparent")
        mid_box.place(relx=0.5, rely=0.5, anchor="center")

        av_cv = tk.Canvas(mid_box, width=104, height=104, bg=t["bg_card"], highlightthickness=0)
        av_cv.pack(pady=(0, 8))
        draw_profile_avatar(av_cv, 52, 52, 46, self.selected_avatar, is_selected=True, accent_color=t["accent"])

        self.result_name_label = ctk.CTkLabel(mid_box, text=ellipsize(self.active_student, 32),
                                              font=font(18, bold=True), text_color=t["text_primary"])
        self.result_name_label.pack()

        self.result_score_label = ctk.CTkLabel(
            mid_box, text=f"{self.round_score} puan", font=font(56, weight="extrabold"),
            text_color=t["text_primary"] if self.round_score >= 0 else t["danger_text"],
        )
        self.result_score_label.pack(pady=(0, 6))

        total_ans = self.correct_count + self.wrong_count
        acc_pct = int(round((self.correct_count / float(total_ans)) * 100)) if total_ans > 0 else 0
        ctk.CTkLabel(
            mid_box,
            text=f"{self.correct_count} doğru  ·  {self.wrong_count} yanlış  ·  isabet %{acc_pct}",
            font=font(15), text_color=t["text_secondary"],
        ).pack()

    def _on_next_student_clicked(self):
        if self._pick_random_student_auto_cycle():
            self.sound.play_reveal()
            self._show_avatar_stage()

    # =========================================================================
    # LİDERLİK TABLOSU VE YARDIMCILAR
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
        self.lb_subtitle.configure(
            text=f"{ellipsize(cname or 'Sınıf seçilmedi', 14)}  ·  sırada {rem_cnt}/{tot_cnt}"
        )

        if not self.leaderboard_records:
            ctk.CTkLabel(
                self.lb_scroll, text="Henüz kimse yarışmadı.\nİlk tur bitince\nburada görünür.",
                font=font(13), text_color=t["text_muted"], justify="center",
            ).pack(pady=32)
            return

        for idx, rec in enumerate(self.leaderboard_records):
            is_top = idx == 0
            row = ctk.CTkFrame(self.lb_scroll, fg_color=t["bg_hover"] if is_top else "transparent",
                               corner_radius=RADIUS_BUTTON)
            row.pack(fill="x", pady=1)

            inner = ctk.CTkFrame(row, fg_color="transparent")
            inner.pack(fill="x", padx=8, pady=6)

            ctk.CTkLabel(inner, text=str(idx + 1), width=22, font=font(14, bold=True),
                         text_color=t["text_primary"] if is_top else t["text_muted"]).pack(side="left")

            av_bg = t["bg_hover"] if is_top else t["bg_card"]
            av_cv = tk.Canvas(inner, width=38, height=38, bg=av_bg, highlightthickness=0)
            av_cv.pack(side="left", padx=(4, 8))
            draw_profile_avatar(av_cv, 19, 19, 17, rec.get("avatar", AVATAR_PROFILES[0]), accent_color=t["accent"])

            name_col = ctk.CTkFrame(inner, fg_color="transparent")
            name_col.pack(side="left", fill="x", expand=True)
            ctk.CTkLabel(name_col, text=ellipsize(rec["student"], 14), font=font(14, bold=True),
                         text_color=t["text_primary"], anchor="w").pack(anchor="w")
            ctk.CTkLabel(name_col, text=f"{rec['correct']} doğru  ·  {rec['wrong']} yanlış", font=font(12),
                         text_color=t["text_secondary"], anchor="w").pack(anchor="w")

            score_val = rec["score"]
            ctk.CTkLabel(inner, text=str(score_val), font=font(17, weight="extrabold"),
                         text_color=t["danger_text"] if score_val < 0 else t["text_primary"]).pack(side="right")

    def _reset_leaderboard_and_cycle(self):
        cname = self.dm.get_active_class()
        if messagebox.askyesno("Liderlik tablosunu sıfırla",
                               "Puanlar silinsin ve bütün öğrenciler yeniden sıraya girsin mi?"):
            self.leaderboard_records.clear()
            if cname:
                self.dm.set_vocab_leaderboard([], cname)
            self.active_student = ""
            self.deck = []
            self.question_index = 0
            self.total_questions = 0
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
        return f"Kendi kelimelerim ({cnt})" if cnt > 0 else "Kendi kelimelerim"

    def refresh_class_and_students(self):
        # Liderlik tablosu sınıf bazında kalıcıdır; sınıf değişince o sınıfın kayıtları yüklenir
        cname = self.dm.get_active_class()
        if cname != self._leaderboard_class:
            self._leaderboard_class = cname
            self.leaderboard_records = self.dm.get_vocab_leaderboard(cname) if cname else []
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
            elif self.current_stage == "playing":
                self._restyle_gameplay()
            elif self.current_stage == "result":
                self._render_result()
        except Exception:
            log_exception()

    def _restyle_gameplay(self):
        """Oyun sürerken tema değişirse ekranı oyunu sıfırlamadan yeni renklerle boyar."""
        t = self.tm.get_theme()
        for idx, btn in enumerate(getattr(self, "option_buttons", [])):
            if btn.winfo_exists():
                btn.configure(**self._option_style(t, self._option_states[idx]))
        if self._play_avatar_cv.winfo_exists():
            self._play_avatar_cv.configure(bg=t["bg_main"])
            self._play_avatar_cv.delete("all")
            draw_profile_avatar(self._play_avatar_cv, 26, 26, 23, self.selected_avatar, accent_color=t["accent"])
        self.lbl_play_name.configure(text_color=t["text_primary"])
        self.lbl_q_counter.configure(text_color=t["text_secondary"])
        self.lbl_correct.configure(text_color=t["success_text"])
        self.lbl_wrong.configure(text_color=t["danger_text"])
        self.lbl_score.configure(text_color=t["danger_text"] if self.round_score < 0 else t["text_primary"])
        self.word_label.configure(text_color=t["text_secondary"] if self.is_paused else t["text_primary"])
        self.feedback_label.configure(text_color=t[self._feedback_key])
        self.unit_chip.configure(text_color=t["text_secondary"])
        if self.is_timed:
            if self.time_left <= 5:
                timer_col, bar_col = t["danger"], t["danger"]
            elif self.time_left <= 10:
                timer_col, bar_col = t["badge_exempt_text"], t["dot_exempt"]
            else:
                timer_col, bar_col = t["text_primary"], t["accent"]
            self.lbl_timer.configure(text_color=timer_col)
            self.time_progress.configure(progress_color=bar_col, fg_color=t["paper_line"])
        else:
            self.lbl_timer.configure(text_color=t["text_secondary"])

    # =========================================================================
    # ÖĞRETMENİN KENDİ KELİMELERİ
    # =========================================================================
    def _open_custom_words_modal(self):
        t = self.tm.get_theme()
        modal = ctk.CTkToplevel(self)
        modal.title("Kendi kelimelerim")
        modal.geometry("560x560")
        modal.minsize(480, 460)
        modal.transient(self.winfo_toplevel())
        modal.grab_set()
        try:
            modal.configure(fg_color=t["bg_main"])
        except Exception:
            pass

        ctk.CTkLabel(modal, text="Kendi kelimelerim", font=font(20, weight="extrabold"),
                     text_color=t["text_primary"], anchor="w").pack(fill="x", padx=20, pady=(18, 2))
        ctk.CTkLabel(modal, text="Eklediğiniz kelimeler seçili ünitenin sorularına karışır.", font=font(14),
                     text_color=t["text_secondary"], anchor="w").pack(fill="x", padx=20, pady=(0, 12))

        inputs_row = ctk.CTkFrame(modal, fg_color="transparent")
        inputs_row.pack(fill="x", padx=20, pady=(0, 4))

        word_entry = self.styled(
            ctk.CTkEntry(inputs_row, placeholder_text="İngilizcesi (ör. utilize)", height=40, font=font(14),
                         corner_radius=RADIUS_BUTTON), ENTRY
        )
        word_entry.pack(side="left", fill="x", expand=True, padx=(0, 6))

        correct_entry = self.styled(
            ctk.CTkEntry(inputs_row, placeholder_text="Türkçesi (ör. yararlanmak)", height=40, font=font(14),
                         corner_radius=RADIUS_BUTTON), ENTRY
        )
        correct_entry.pack(side="left", fill="x", expand=True, padx=(0, 6))

        for ent in (word_entry, correct_entry):
            ent.bind("<Control-v>", lambda _e, w=ent: paste_into_widget(w))
            ent.bind("<Control-V>", lambda _e, w=ent: paste_into_widget(w))

        status_lbl = ctk.CTkLabel(modal, text="", font=font(13), text_color=t["text_secondary"], anchor="w")
        status_lbl.pack(fill="x", padx=20, pady=(0, 4))

        opt_row = ctk.CTkFrame(modal, fg_color="transparent")
        opt_row.pack(fill="x", padx=20, pady=(0, 8))

        only_custom_var = ctk.BooleanVar(value=bool(self.dm.get_setting("vocab_only_custom", False)))

        def on_toggle_only_custom():
            self.dm.set_setting("vocab_only_custom", bool(only_custom_var.get()))
            self.sound.play_tick()

        ctk.CTkCheckBox(
            opt_row, text="Yalnızca eklediğim kelimeleri sor", variable=only_custom_var,
            command=on_toggle_only_custom, font=font(14), text_color=t["text_primary"],
            fg_color=t["accent"], hover_color=t["accent_hover"], border_color=t["border"],
            corner_radius=6,
        ).pack(side="left")

        count_lbl = ctk.CTkLabel(opt_row, text="", font=font(13), text_color=t["text_secondary"])
        count_lbl.pack(side="right")

        list_scroll = ctk.CTkScrollableFrame(
            modal, corner_radius=RADIUS_CARD, fg_color=t["bg_card"], border_width=1, border_color=t["border"],
            scrollbar_button_color=t["border"], scrollbar_button_hover_color=t["text_muted"],
        )
        list_scroll.pack(fill="both", expand=True, padx=20, pady=(0, 12))

        def refresh_words_list():
            for ch in list_scroll.winfo_children():
                ch.destroy()
            words = self.dm.get_custom_vocabulary()
            count_lbl.configure(text=f"{len(words)} kelime")
            if self.current_stage == "setup":
                self._show_setup_stage()

            if not words:
                ctk.CTkLabel(list_scroll, text="Henüz kelime eklemediniz.", font=font(14),
                             text_color=t["text_muted"]).pack(pady=36)
                return

            for item in reversed(words):
                w_text = item.get("word", "")
                c_text = item.get("correct", "")
                row = ctk.CTkFrame(list_scroll, fg_color="transparent", height=ROW_HEIGHT)
                row.pack(fill="x", padx=4, pady=1)

                ctk.CTkLabel(row, text=w_text, font=font(15, bold=True), text_color=t["text_primary"],
                             anchor="w").pack(side="left", padx=(8, 10), pady=6)
                ctk.CTkLabel(row, text=c_text, font=font(15), text_color=t["text_secondary"],
                             anchor="w").pack(side="left", fill="x", expand=True, pady=6)
                button(row, "Sil", kind="quiet", width=52, height=32, font=font(13), theme_manager=self.tm,
                       command=lambda target_w=w_text: on_delete_word(target_w)).pack(side="right", padx=4)

        def on_add_single(_event=None):
            w_val = word_entry.get().strip()
            c_val = correct_entry.get().strip()
            ok, msg = self.dm.add_custom_word(w_val, c_val)
            if not ok:
                status_lbl.configure(text=msg, text_color=t["danger_text"])
                return
            word_entry.delete(0, "end")
            correct_entry.delete(0, "end")
            word_entry.focus_set()
            status_lbl.configure(text=msg, text_color=t["success_text"])
            self.sound.play_tick()
            refresh_words_list()

        def on_delete_word(target_w):
            self.dm.remove_custom_word(target_w)
            self.sound.play_tick()
            refresh_words_list()

        button(inputs_row, "Ekle", width=80, height=40, theme_manager=self.tm,
               command=on_add_single).pack(side="left")

        word_entry.bind("<Return>", lambda _e: correct_entry.focus_set())
        correct_entry.bind("<Return>", on_add_single)

        bottom_bar = ctk.CTkFrame(modal, fg_color="transparent")
        bottom_bar.pack(fill="x", padx=20, pady=(0, 16))
        button(bottom_bar, "Kapat", width=110, height=40, theme_manager=self.tm,
               command=modal.destroy).pack(side="right")

        refresh_words_list()
