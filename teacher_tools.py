from tkinter import messagebox
import customtkinter as ctk
import random

from vocabulary_game import VocabularyGameFrame
from theme_manager import log_exception
from ui_kit import (
    ThemedMixin, font, button, attach_context_menu, ellipsize,
    BTN_PRIMARY, BTN_SECONDARY, BTN_QUIET,
    CARD, TEXTBOX, OPTION_MENU, TEXT_PRIMARY, TEXT_SECONDARY,
    RADIUS_BUTTON, RADIUS_CARD,
)

TOOL_TABS = ("Ders sayacı", "Gruplar", "Kelime yarışması", "Notlar")
# Grup kartlarının sol şeridi sırayla bu tema renklerini kullanır
GROUP_STRIPE_KEYS = ("accent", "action", "success", "badge_exempt_text")


class TeacherToolsFrame(ThemedMixin, ctk.CTkFrame):
    """
    Novaboard - Öğretmen araçları.
    Ders sayacı, grup oluşturucu, kelime yarışması ve ders notları.
    """

    def __init__(self, master, data_manager, sound_player, theme_manager):
        super().__init__(master, fg_color="transparent")
        self.dm = data_manager
        self.sound = sound_player
        self.tm = theme_manager

        self._timer_seconds_total = 300  # 5 dakika varsayılan
        self._timer_seconds_left = 300
        self._timer_running = False
        self._timer_after_id = None
        self._active_tool = TOOL_TABS[0]
        self._last_groups = []

        self._setup_ui()
        self.tm.register_callback(self.apply_theme)

    def _setup_ui(self):
        self.tab_bar = ctk.CTkFrame(self, fg_color="transparent")
        self.tab_bar.pack(fill="x", pady=(4, 14))
        self.tool_buttons = {}
        for label in TOOL_TABS:
            b = button(self.tab_bar, label, kind="quiet", height=36, font=font(14, bold=True),
                       command=lambda l=label: self._on_tab_changed(l))
            b.pack(side="left", padx=(0, 6))
            self.tool_buttons[label] = b

        self.content_container = ctk.CTkFrame(self, fg_color="transparent")
        self.content_container.pack(fill="both", expand=True)

        self.timer_frame = ctk.CTkFrame(self.content_container, fg_color="transparent")
        self.groups_frame = ctk.CTkFrame(self.content_container, fg_color="transparent")
        self.vocab_frame = VocabularyGameFrame(
            self.content_container, data_manager=self.dm, sound_player=self.sound, theme_manager=self.tm
        )
        self.notes_frame = ctk.CTkFrame(self.content_container, fg_color="transparent")

        self._setup_timer_ui()
        self._setup_groups_ui()
        self._setup_notes_ui()

        self.timer_frame.pack(fill="both", expand=True)
        self._refresh_tool_buttons()

    def _refresh_tool_buttons(self):
        t = self.tm.get_theme()
        # Alt sekmeler ana sekmelerden daha sakin: seçili olan açık bir zeminle belirir
        for label, b in self.tool_buttons.items():
            if label == self._active_tool:
                b.configure(fg_color=t["bg_hover"], hover_color=t["bg_hover"], text_color=t["text_primary"])
            else:
                b.configure(fg_color="transparent", hover_color=t["bg_hover"], text_color=t["text_secondary"])

    def _on_tab_changed(self, choice):
        for f in (self.timer_frame, self.groups_frame, self.vocab_frame, self.notes_frame):
            f.pack_forget()

        key = choice.lower()
        if "saya" in key:
            self._active_tool = TOOL_TABS[0]
            self.timer_frame.pack(fill="both", expand=True)
        elif "grup" in key:
            self._active_tool = TOOL_TABS[1]
            self.refresh_groups_class_info()
            self.groups_frame.pack(fill="both", expand=True)
        elif "kelime" in key:
            self._active_tool = TOOL_TABS[2]
            self.vocab_frame.refresh_class_and_students()
            self.vocab_frame.pack(fill="both", expand=True)
        elif "not" in key:
            self._active_tool = TOOL_TABS[3]
            self.notes_frame.pack(fill="both", expand=True)
        self._refresh_tool_buttons()

    # =========================================================================
    # 1. DERS SAYACI
    # =========================================================================
    def _setup_timer_ui(self):
        self.timer_card = self.styled(
            ctk.CTkFrame(self.timer_frame, corner_radius=RADIUS_CARD, border_width=1), CARD
        )
        self.timer_card.pack(fill="both", expand=True)

        inner = ctk.CTkFrame(self.timer_card, fg_color="transparent")
        inner.place(relx=0.5, rely=0.5, anchor="center")

        self.timer_display = self.styled(
            ctk.CTkLabel(inner, text="05:00", font=font(104, weight="extrabold")), TEXT_PRIMARY
        )
        self.timer_display.pack()

        self.timer_status = self.styled(ctk.CTkLabel(inner, text="Süreyi seçip başlatın", font=font(15)),
                                        TEXT_SECONDARY)
        self.timer_status.pack(pady=(0, 20))

        self.presets_frame = ctk.CTkFrame(inner, fg_color="transparent")
        self.presets_frame.pack()

        self.preset_buttons = []
        for minutes in [1, 3, 5, 10, 15, 20]:
            btn = self.styled(
                button(self.presets_frame, f"{minutes} dk", height=40, width=72,
                       command=lambda m=minutes: self._set_timer_minutes(m)),
                BTN_SECONDARY,
            )
            btn.pack(side="left", padx=4)
            self.preset_buttons.append(btn)

        self.timer_ctrl_frame = ctk.CTkFrame(inner, fg_color="transparent")
        self.timer_ctrl_frame.pack(pady=(24, 0))

        self.timer_start_btn = self.styled(
            button(self.timer_ctrl_frame, "Başlat", kind="primary", width=150, command=self._toggle_timer),
            BTN_PRIMARY,
        )
        self.timer_start_btn.pack(side="left", padx=6)

        self.timer_add_btn = self.styled(
            button(self.timer_ctrl_frame, "+1 dk", width=90, command=self._add_timer_minute), BTN_SECONDARY
        )
        self.timer_add_btn.pack(side="left", padx=6)

        self.timer_reset_btn = self.styled(
            button(self.timer_ctrl_frame, "Sıfırla", kind="quiet", width=90, command=self._reset_timer), BTN_QUIET
        )
        self.timer_reset_btn.pack(side="left", padx=6)

    def _cancel_timer(self):
        self._timer_running = False
        if self._timer_after_id:
            self.after_cancel(self._timer_after_id)
            self._timer_after_id = None

    def _set_timer_minutes(self, minutes):
        self._cancel_timer()
        self._timer_seconds_total = minutes * 60
        self._timer_seconds_left = self._timer_seconds_total
        self._update_timer_display()
        self.timer_start_btn.configure(text="Başlat")
        self.timer_status.configure(text=f"{minutes} dakika")

    def _add_timer_minute(self):
        self._timer_seconds_left += 60
        self._update_timer_display()

    def _toggle_timer(self):
        if self._timer_running:
            self._cancel_timer()
            self.timer_start_btn.configure(text="Devam et")
            self.timer_status.configure(text="Duraklatıldı")
        else:
            if self._timer_seconds_left <= 0:
                self._timer_seconds_left = self._timer_seconds_total
            self._timer_running = True
            self.timer_start_btn.configure(text="Duraklat")
            self.timer_status.configure(text="Süre işliyor")
            self._timer_tick()

    def _timer_tick(self):
        if not self._timer_running:
            return
        if self._timer_seconds_left > 0:
            self._timer_seconds_left -= 1
            self._update_timer_display()
            self._timer_after_id = self.after(1000, self._timer_tick)
        else:
            self._timer_running = False
            self.timer_start_btn.configure(text="Yeniden başlat")
            self.timer_status.configure(text="Süre doldu")
            self.sound.play_timer_alarm()

    def _reset_timer(self):
        self._cancel_timer()
        self._timer_seconds_left = self._timer_seconds_total
        self._update_timer_display()
        self.timer_start_btn.configure(text="Başlat")
        self.timer_status.configure(text="Sıfırlandı")

    def _update_timer_display(self):
        mins, secs = divmod(self._timer_seconds_left, 60)
        self.timer_display.configure(text=f"{mins:02d}:{secs:02d}")

    # =========================================================================
    # 2. GRUP OLUŞTURUCU
    # =========================================================================
    def _setup_groups_ui(self):
        self.groups_ctrl = ctk.CTkFrame(self.groups_frame, fg_color="transparent")
        self.groups_ctrl.pack(fill="x", pady=(0, 12))

        self.groups_class_label = self.styled(
            ctk.CTkLabel(self.groups_ctrl, text="", font=font(15, bold=True)), TEXT_PRIMARY
        )
        self.groups_class_label.pack(side="left")

        self.copy_groups_btn = self.styled(
            button(self.groups_ctrl, "Kopyala", kind="quiet", width=90, height=40,
                   command=self._copy_groups_to_clipboard),
            BTN_QUIET,
        )
        self.copy_groups_btn.pack(side="right")

        self.make_groups_btn = self.styled(
            button(self.groups_ctrl, "Grupları oluştur", kind="primary", height=40,
                   command=self._generate_random_groups),
            BTN_PRIMARY,
        )
        self.make_groups_btn.pack(side="right", padx=(0, 8))

        self.group_num_spin = self.styled(
            ctk.CTkOptionMenu(self.groups_ctrl, values=[f"{n} grup" for n in range(2, 9)], width=120, height=40,
                              corner_radius=RADIUS_BUTTON, font=font(14), dropdown_font=font(14)),
            OPTION_MENU,
        )
        self.group_num_spin.set("4 grup")
        self.group_num_spin.pack(side="right", padx=(0, 8))

        self.groups_scroll = self.styled(
            ctk.CTkScrollableFrame(self.groups_frame, corner_radius=0),
            fg_color="bg_main", scrollbar_button_color="border", scrollbar_button_hover_color="text_muted",
        )
        self.groups_scroll.pack(fill="both", expand=True)
        self._last_groups_text = ""
        self._render_groups()

    def refresh_groups_class_info(self):
        cname = self.dm.get_active_class()
        active_count = len(self.dm.get_active_students(cname))
        if cname:
            self.groups_class_label.configure(text=f"{ellipsize(cname, 20)}  ·  {active_count} öğrenci")
        else:
            self.groups_class_label.configure(text="Sınıf seçilmedi")
        self.vocab_frame.refresh_class_and_students()

    def _generate_random_groups(self):
        cname = self.dm.get_active_class()
        if not cname:
            messagebox.showinfo("Sınıf seçilmedi", "Önce Sınıf listesi sekmesinden bir sınıf seçin.")
            return

        pool = list(self.dm.get_active_students(cname))
        if not pool:
            messagebox.showinfo("Öğrenci yok", "Bu sınıfta gruplara ayrılacak öğrenci yok.")
            return

        random.shuffle(pool)
        num_groups = max(1, min(len(pool), int(self.group_num_spin.get().split()[0])))

        groups = [[] for _ in range(num_groups)]
        for idx, student in enumerate(pool):
            groups[idx % num_groups].append(student)

        self._last_groups = groups
        lines = [f"{cname} grupları"]
        for g_idx, members in enumerate(groups, start=1):
            lines.append(f"\n{g_idx}. grup: {', '.join(members)}")
        self._last_groups_text = "\n".join(lines)
        self._render_groups()
        self.sound.play_reveal()

    def _render_groups(self):
        for widget in self.groups_scroll.winfo_children():
            widget.destroy()
        t = self.tm.get_theme()

        if not self._last_groups:
            ctk.CTkLabel(
                self.groups_scroll, text="Grup sayısını seçip \"Grupları oluştur\"a basın.\n"
                                         "Muaf işaretli öğrenciler gruplara katılmaz.",
                font=font(15), text_color=t["text_secondary"], justify="center",
            ).pack(pady=48)
            return

        for g_idx, members in enumerate(self._last_groups, start=1):
            card = ctk.CTkFrame(self.groups_scroll, fg_color=t["bg_card"], corner_radius=RADIUS_BUTTON,
                                border_width=1, border_color=t["border"])
            card.pack(fill="x", padx=(0, 6), pady=4)

            stripe_key = GROUP_STRIPE_KEYS[(g_idx - 1) % len(GROUP_STRIPE_KEYS)]
            ctk.CTkFrame(card, width=6, height=20, corner_radius=3, fg_color=t[stripe_key]).pack(
                side="left", fill="y", padx=(8, 0), pady=10
            )
            body = ctk.CTkFrame(card, fg_color="transparent")
            body.pack(side="left", fill="both", expand=True, padx=14, pady=10)
            ctk.CTkLabel(
                body, text=f"{g_idx}. grup  ·  {len(members)} öğrenci", font=font(15, bold=True),
                text_color=t["text_primary"], anchor="w",
            ).pack(fill="x")
            ctk.CTkLabel(
                body, text=", ".join(members), font=font(15), text_color=t["text_secondary"],
                wraplength=640, justify="left", anchor="w",
            ).pack(fill="x")

    def _copy_groups_to_clipboard(self):
        if not self._last_groups_text:
            messagebox.showinfo("Henüz grup yok", "Önce \"Grupları oluştur\"a basın.")
            return
        self.clipboard_clear()
        self.clipboard_append(self._last_groups_text)
        messagebox.showinfo("Kopyalandı", "Grup listesi panoya kopyalandı.")

    # =========================================================================
    # 3. DERS NOTLARI
    # =========================================================================
    def _setup_notes_ui(self):
        header_frame = ctk.CTkFrame(self.notes_frame, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 10))

        self.notes_title_lbl = self.styled(
            ctk.CTkLabel(header_frame, text="Notlarınız kendiliğinden kaydedilir.", font=font(14)),
            TEXT_SECONDARY,
        )
        self.notes_title_lbl.pack(side="left")

        self.clear_note_btn = self.styled(
            button(header_frame, "Temizle", kind="quiet", width=90, height=40, command=self._clear_notes),
            BTN_QUIET,
        )
        self.clear_note_btn.pack(side="right")

        self.save_note_btn = self.styled(
            button(header_frame, "Kaydet", width=90, height=40, command=self._save_notes), BTN_SECONDARY
        )
        self.save_note_btn.pack(side="right", padx=(0, 6))

        self.notes_textbox = self.styled(
            ctk.CTkTextbox(self.notes_frame, font=font(17), corner_radius=RADIUS_CARD, border_width=1,
                           border_spacing=14, wrap="word"),
            TEXTBOX, fg_color="bg_card", border_color="border",
        )
        self.notes_textbox.pack(fill="both", expand=True)
        try:
            self.notes_textbox._textbox.configure(spacing1=4, spacing3=4)
        except Exception:
            pass
        attach_context_menu(self.notes_textbox, self.tm)

        saved = self.dm.get_setting("quick_notes", "")
        if saved:
            self.notes_textbox.insert("1.0", saved)

        # Yazarken otomatik kaydet (son tuştan 1,5 sn sonra); "Kaydet" butonu yine çalışır
        self._notes_autosave_id = None
        self.notes_textbox.bind("<KeyRelease>", self._schedule_notes_autosave, add="+")

    def _schedule_notes_autosave(self, _event=None):
        if self._notes_autosave_id:
            try:
                self.after_cancel(self._notes_autosave_id)
            except Exception:
                pass
        self._notes_autosave_id = self.after(1500, self._autosave_notes)

    def _autosave_notes(self):
        self._notes_autosave_id = None
        try:
            text = self.notes_textbox.get("1.0", "end-1c")
        except Exception:
            return
        if text != self.dm.get_setting("quick_notes", ""):
            self.dm.set_setting("quick_notes", text)

    def _save_notes(self):
        self.dm.set_setting("quick_notes", self.notes_textbox.get("1.0", "end-1c"))
        messagebox.showinfo("Kaydedildi", "Notlarınız kaydedildi.")

    def _clear_notes(self):
        if not self.notes_textbox.get("1.0", "end-1c").strip():
            return
        if not messagebox.askyesno("Notları temizle", "Bütün notlar silinsin mi?"):
            return
        self.notes_textbox.delete("1.0", "end")
        self.dm.set_setting("quick_notes", "")

    # =========================================================================
    # TEMA
    # =========================================================================
    def apply_theme(self):
        try:
            super().apply_theme()
            self._refresh_tool_buttons()
            self._render_groups()
            self.vocab_frame.apply_theme()
        except Exception:
            log_exception()
