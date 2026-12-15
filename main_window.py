import os
import sys
import subprocess
from tkinter import messagebox
import tkinter.font as tkfont
import customtkinter as ctk

from teacher_tools import TeacherToolsFrame
from settings_tab import SettingsTab
from ui_kit import (
    ThemedMixin, font, set_window_icon, center_window,
    attach_context_menu, paste_into_widget,
    button, status_chip, menu_button, ellipsize, fit_text,
    BTN_PRIMARY, BTN_SECONDARY, BTN_QUIET, BTN_SELECTED,
    ENTRY, TEXT_PRIMARY, TEXT_SECONDARY,
    RADIUS_BUTTON, RADIUS_CARD, ROW_HEIGHT,
)

MAIN_TABS = ("Sınıf listesi", "Öğretmen araçları", "Ayarlar")


class MainWindow(ThemedMixin, ctk.CTk):
    """
    Novaboard - Ana pencere.
    Solda sınıflar, sağda üç sekme:
      1. Sınıf listesi     (öğrenci ekleme, arama, durum değiştirme, geçmiş)
      2. Öğretmen araçları (ders sayacı, grup oluşturucu, kelime yarışması, notlar)
      3. Ayarlar           (tema, yazı, ses, kalem, yedekleme)
    """

    def __init__(self, data_manager, sound_player, theme_manager, on_launch_corner_mode, on_launch_screen_pen=None):
        super().__init__()
        self.dm = data_manager
        self.sound = sound_player
        self.tm = theme_manager
        self.on_launch_corner_mode = on_launch_corner_mode
        self.on_launch_screen_pen = on_launch_screen_pen

        self.title("Novaboard")
        set_window_icon(self, default=True)

        # Ekran ölçüleri fiziksel piksel; CTk pencere boyutunu ölçekle çarpar, konumu çarpmaz.
        screen_w, screen_h = self.winfo_screenwidth(), self.winfo_screenheight()
        try:
            scale = ctk.ScalingTracker.get_window_scaling(self)
        except Exception:
            scale = 1.0
        win_w = min(1080, max(780, int(screen_w * 0.82 / scale)))
        win_h = min(720, max(520, int(screen_h * 0.80 / scale)))
        pos_x = max(0, int((screen_w - win_w * scale) // 2))
        pos_y = max(0, int((screen_h - win_h * scale) // 2) - 20)
        self.geometry(f"{win_w}x{win_h}+{pos_x}+{pos_y}")
        self.minsize(780, 520)

        self.search_filter = ""
        self._active_tab = MAIN_TABS[0]
        self._setup_layout()
        self.refresh_all()
        self.apply_theme()
        self.tm.register_callback(self.apply_theme)

        self.deiconify()
        self.lift()

    # =========================================================================
    # ANA YERLEŞİM (Sol kenar çubuğu + sağda sekmeler)
    # =========================================================================
    def _setup_layout(self):
        self.styled(self, fg_color="bg_main")
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        self._setup_sidebar()
        self._setup_main_area()

    def log_action(self, message: str, latency_ms: float = None):
        """Eski sürümlerle uyumluluk için duruyor (güncelleyici çağırıyor); bir şey göstermez."""
        pass

    def _setup_sidebar(self):
        self.sidebar_frame = self.styled(ctk.CTkFrame(self, width=240, corner_radius=0), fg_color="bg_sidebar")
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_propagate(False)
        self.sidebar_frame.grid_rowconfigure(2, weight=1)
        self.sidebar_frame.grid_columnconfigure(0, weight=1)

        app_title = self.dm.get_setting("app_custom_title", "Novaboard") or "Novaboard"
        app_subtitle = self.dm.get_setting("app_custom_subtitle", "Sınıflarım") or "Sınıflarım"
        if app_subtitle in ("Sınıf Listesi", "Sınıf Yönetimi"):  # eski varsayılanlar
            app_subtitle = "Sınıflarım"

        self.logo_label = self.styled(
            ctk.CTkLabel(self.sidebar_frame, text=app_title, font=font(24, weight="extrabold"), anchor="w"),
            TEXT_PRIMARY,
        )
        self.logo_label.grid(row=0, column=0, padx=20, pady=(22, 0), sticky="ew")

        self.subtitle_label = self.styled(
            ctk.CTkLabel(self.sidebar_frame, text=app_subtitle, font=font(13), anchor="w"), TEXT_SECONDARY
        )
        self.subtitle_label.grid(row=1, column=0, padx=20, pady=(0, 14), sticky="ew")

        self.class_scroll = self.styled(
            ctk.CTkScrollableFrame(self.sidebar_frame, corner_radius=0),
            fg_color="bg_sidebar", scrollbar_button_color="border", scrollbar_button_hover_color="text_muted",
        )
        self.class_scroll.grid(row=2, column=0, padx=8, pady=0, sticky="nsew")

        self.add_class_btn = self.styled(
            button(self.sidebar_frame, "+ Sınıf ekle", kind="quiet", command=self._prompt_add_class,
                   height=40, border_width=1, font=font(14, bold=True)),
            BTN_QUIET, border_color="border",
        )
        self.add_class_btn.grid(row=3, column=0, padx=16, pady=(8, 18), sticky="ew")

    def _setup_main_area(self):
        self.main_frame = self.styled(ctk.CTkFrame(self, corner_radius=0), fg_color="bg_main")
        self.main_frame.grid(row=0, column=1, sticky="nsew")
        self.main_frame.grid_rowconfigure(1, weight=1)
        self.main_frame.grid_columnconfigure(0, weight=1)

        self.top_bar = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.top_bar.grid(row=0, column=0, padx=24, pady=(16, 6), sticky="ew")

        self.tab_buttons = {}
        for label in MAIN_TABS:
            btn = button(self.top_bar, label, kind="quiet", height=38, font=font(14, bold=True),
                         command=lambda l=label: self._on_main_tab_changed(l))
            btn.pack(side="left", padx=(0, 6))
            self.tab_buttons[label] = btn

        self.launch_corner_btn = button(self.top_bar, "Derse başla", kind="primary",
                                        command=self.launch_corner_mode, height=40)
        self.launch_corner_btn.pack(side="right")

        self.tab_container = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.tab_container.grid(row=1, column=0, sticky="nsew", padx=24, pady=(6, 16))
        self.tab_container.grid_rowconfigure(0, weight=1)
        self.tab_container.grid_columnconfigure(0, weight=1)

        self.tab_roster = ctk.CTkFrame(self.tab_container, fg_color="transparent")
        self.tab_roster.grid(row=0, column=0, sticky="nsew")
        self._setup_roster_tab()

        self.tab_tools = TeacherToolsFrame(
            self.tab_container, data_manager=self.dm, sound_player=self.sound, theme_manager=self.tm
        )

        self.tab_theme = SettingsTab(
            self.tab_container, data_manager=self.dm, sound_player=self.sound, theme_manager=self.tm,
            on_restart=self._restart_app, on_branding_changed=self._on_branding_changed,
        )
        self._refresh_tab_buttons()

    def _refresh_tab_buttons(self):
        t = self.tm.get_theme()
        for label, btn in self.tab_buttons.items():
            style = BTN_SELECTED if label == self._active_tab else BTN_QUIET
            btn.configure(fg_color=t.get(style["fg_color"], style["fg_color"]),
                          hover_color=t[style["hover_color"]], text_color=t[style["text_color"]])
        # Her ekranda tek mercan buton: araç ve ayar sekmelerinde kendi ana eylemleri var
        style = BTN_PRIMARY if self._active_tab == MAIN_TABS[0] else BTN_SECONDARY
        self.launch_corner_btn.configure(
            fg_color=t[style["fg_color"]], hover_color=t[style["hover_color"]], text_color=t[style["text_color"]],
            border_width=0 if style is BTN_PRIMARY else 1, border_color=t["border"],
        )

    def _on_main_tab_changed(self, choice):
        for tab in (self.tab_roster, self.tab_tools, self.tab_theme):
            tab.grid_remove()

        key = str(choice).lower()
        if choice == MAIN_TABS[0] or "sınıf" in key or "öğrenci" in key:
            self._active_tab = MAIN_TABS[0]
            self.tab_roster.grid(row=0, column=0, sticky="nsew")
            self.refresh_roster()
        elif choice == MAIN_TABS[1] or "araç" in key:
            self._active_tab = MAIN_TABS[1]
            self.tab_tools.refresh_groups_class_info()
            self.tab_tools.grid(row=0, column=0, sticky="nsew")
        elif choice == MAIN_TABS[2] or "ayar" in key or "görünüm" in key:
            self._active_tab = MAIN_TABS[2]
            self.tab_theme.grid(row=0, column=0, sticky="nsew")
        self._refresh_tab_buttons()

    # =========================================================================
    # SEKME 1: SINIF LİSTESİ
    # =========================================================================
    def _setup_roster_tab(self):
        self.tab_roster.grid_rowconfigure(2, weight=1)
        self.tab_roster.grid_columnconfigure(0, weight=1)

        # Başlık: sınıf adı, tek satır özet ve "⋯" menüsü
        self.header_frame = ctk.CTkFrame(self.tab_roster, fg_color="transparent")
        self.header_frame.grid(row=0, column=0, pady=(6, 12), sticky="ew")

        title_box = ctk.CTkFrame(self.header_frame, fg_color="transparent")
        title_box.pack(side="left")
        self.current_class_title = self.styled(
            ctk.CTkLabel(title_box, text="Sınıf listesi", font=font(26, weight="extrabold"), anchor="w"),
            TEXT_PRIMARY,
        )
        self.current_class_title.pack(anchor="w")
        self.summary_label = self.styled(
            ctk.CTkLabel(title_box, text="", font=font(14), anchor="w"), TEXT_SECONDARY
        )
        self.summary_label.pack(anchor="w")

        self.class_menu_btn = self.styled(
            menu_button(self.header_frame, [
                ("Söz alanları göster", self._open_history_dialog),
                ("Seçimleri sıfırla", self._confirm_reset_cycle),
                None,
                ("Sınıfın adını değiştir", self._prompt_rename_class),
                ("Listeyi temizle", self._confirm_clear_roster),
                ("Sınıfı sil", self._confirm_delete_class),
            ], self.tm, text="Sınıf işlemleri  ⋯", font=font(14, bold=True), width=150, height=40,
               border_width=1),
            BTN_SECONDARY,
        )
        self.class_menu_btn.pack(side="right", anchor="n", pady=(4, 0))

        # Araç satırı: arama, tek öğrenci ekleme, toplu ekleme
        self.toolbar_frame = ctk.CTkFrame(self.tab_roster, fg_color="transparent")
        self.toolbar_frame.grid(row=1, column=0, pady=(0, 12), sticky="ew")

        self.search_entry = self.styled(
            ctk.CTkEntry(self.toolbar_frame, placeholder_text="Listede ara", height=40, width=200,
                         corner_radius=RADIUS_BUTTON, font=font(14)),
            ENTRY,
        )
        self.search_entry.pack(side="left")
        self.search_entry.bind("<KeyRelease>", self._on_search_typed)
        attach_context_menu(self.search_entry, self.tm)

        self.bulk_paste_btn = self.styled(
            button(self.toolbar_frame, "Toplu ekle", command=self._open_bulk_paste_dialog, height=40, width=110),
            BTN_SECONDARY,
        )
        self.bulk_paste_btn.pack(side="right")

        self.add_single_btn = self.styled(
            button(self.toolbar_frame, "Ekle", command=self._add_single_student, height=40, width=70),
            BTN_SECONDARY,
        )
        self.add_single_btn.pack(side="right", padx=(6, 10))

        self.single_entry = self.styled(
            ctk.CTkEntry(self.toolbar_frame, placeholder_text="Öğrenci adı ve soyadı", width=220, height=40,
                         corner_radius=RADIUS_BUTTON, font=font(14)),
            ENTRY,
        )
        self.single_entry.pack(side="right")
        self.single_entry.bind("<Return>", lambda e: self._add_single_student())
        attach_context_menu(self.single_entry, self.tm)

        # Öğrenci satırları
        self.roster_scroll = self.styled(
            ctk.CTkScrollableFrame(self.tab_roster, corner_radius=0),
            fg_color="bg_main", scrollbar_button_color="border", scrollbar_button_hover_color="text_muted",
        )
        self.roster_scroll.grid(row=2, column=0, sticky="nsew")

    # =========================================================================
    # SEKME 3: AYARLAR (settings_tab.py)
    # =========================================================================
    def _on_branding_changed(self, title, subtitle):
        self.logo_label.configure(text=title)
        self.subtitle_label.configure(text=subtitle)

    def _restart_app(self):
        """Programı yeni tema, ölçek ve yazı tipi ayarlarıyla temiz bir şekilde yeniden başlatır."""
        try:
            clean_env = os.environ.copy()
            clean_env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
            for key in list(clean_env.keys()):
                if key.startswith(("_PYI", "_MEI")) or key in ("PYTHONPATH", "PYTHONHOME", "TCL_LIBRARY", "TK_LIBRARY"):
                    clean_env.pop(key, None)

            creation_flags = 0
            if sys.platform == "win32":
                creation_flags = (
                    getattr(subprocess, "DETACHED_PROCESS", 0x00000008)
                    | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0x00000200)
                )

            if getattr(sys, "frozen", False):
                target = os.path.abspath(sys.executable)
                app_dir = os.path.dirname(target)
                cmd = [target]
            else:
                app_dir = os.path.dirname(os.path.abspath(__file__))
                app_py = os.path.join(app_dir, "app.py")
                target = app_py if os.path.exists(app_py) else os.path.abspath(sys.argv[0])
                cmd = [sys.executable, target]

            subprocess.Popen(cmd, env=clean_env, cwd=app_dir, creationflags=creation_flags, close_fds=True)
        except Exception as e:
            print(f"Yeniden başlatma hatası: {e}")
            self.apply_theme()
            return

        try:
            self.destroy()
        except Exception:
            pass
        os._exit(0)

    # =========================================================================
    # LİSTE YENİLEME (Sol kenar çubuğu ve öğrenci satırları)
    # =========================================================================
    def _on_search_typed(self, _event):
        self.search_filter = self.search_entry.get().strip().lower()
        self.refresh_roster()

    def launch_corner_mode(self):
        active = self.dm.get_active_class()
        if not active:
            messagebox.showwarning(
                "Önce bir sınıf ekleyin",
                "Derse başlamak için soldaki \"+ Sınıf ekle\" ile bir sınıf oluşturun.",
            )
            return

        if not self.dm.get_all_students(active):
            messagebox.showwarning(
                "Sınıfta öğrenci yok",
                f"{active} sınıfında henüz öğrenci yok.\n\"Toplu ekle\" ile listenizi yapıştırabilirsiniz.",
            )
            return

        self.withdraw()
        self.on_launch_corner_mode()

    def refresh_all(self):
        self.refresh_classes_sidebar()
        self.refresh_roster()

    def refresh_classes_sidebar(self):
        t = self.tm.get_theme()
        for widget in self.class_scroll.winfo_children():
            widget.destroy()

        class_names = self.dm.get_class_names()
        active = self.dm.get_active_class()

        if not class_names:
            ctk.CTkLabel(
                self.class_scroll,
                text="Henüz sınıf yok.\nAşağıdan ilk sınıfınızı ekleyin.",
                font=font(13),
                text_color=t["text_secondary"],
                justify="left",
                anchor="w",
            ).pack(fill="x", padx=8, pady=12)
            return

        for cname in class_names:
            count = len(self.dm.get_all_students(cname))
            is_active = cname == active
            style = BTN_SELECTED if is_active else BTN_QUIET
            ctk.CTkButton(
                self.class_scroll,
                text=f"{ellipsize(cname, 16)}  ·  {count}",
                anchor="w",
                height=40,
                corner_radius=RADIUS_BUTTON,
                font=font(14, bold=True),
                fg_color=t[style["fg_color"]] if style["fg_color"] != "transparent" else "transparent",
                hover_color=t[style["hover_color"]],
                text_color=t[style["text_color"]] if is_active else t["text_primary"],
                command=lambda cn=cname: self._select_class(cn),
            ).pack(fill="x", padx=4, pady=2)

    def _select_class(self, class_name):
        self.dm.set_active_class(class_name)
        self.refresh_all()
        if hasattr(self, "tab_tools"):
            self.tab_tools.refresh_groups_class_info()

    @staticmethod
    def roster_summary(total, picked, remaining, exempt):
        """Sınıf başlığının altındaki tek satırlık özet."""
        parts = [f"{total} öğrenci", f"{picked} söz aldı", f"{remaining} sırada"]
        if exempt:
            parts.append(f"{exempt} muaf")
        return "  ·  ".join(parts)

    def refresh_roster(self):
        active = self.dm.get_active_class()
        classes = self.dm.get_class_names()
        t = self.tm.get_theme()

        for widget in self.roster_scroll.winfo_children():
            widget.destroy()

        if not classes or not active:
            self.current_class_title.configure(text="Hoş geldiniz")
            self.summary_label.configure(text="Başlamak için bir sınıf ekleyin.")
            self._render_empty_welcome(t)
            return

        self.current_class_title.configure(text=ellipsize(active, 28))

        all_students = self.dm.get_all_students(active)
        picked_set = set(self.dm.get_picked_students(active))
        remaining = self.dm.get_remaining_students(active)
        exempt = sum(1 for s in all_students if self.dm.get_student_status(s, active) == "exempt")
        self.summary_label.configure(
            text=self.roster_summary(len(all_students), len(picked_set), len(remaining), exempt)
        )

        filtered = [
            (idx + 1, s)
            for idx, s in enumerate(all_students)
            if not self.search_filter or self.search_filter in s.lower()
        ]

        if not filtered:
            msg = (
                "Bu sınıfta henüz öğrenci yok.\nYukarıdan tek tek ya da \"Toplu ekle\" ile listenizi ekleyin."
                if not all_students
                else "Aramanızla eşleşen öğrenci yok."
            )
            ctk.CTkLabel(
                self.roster_scroll, text=msg, font=font(15), text_color=t["text_secondary"], justify="center"
            ).pack(pady=40)
            return

        for original_num, name in filtered:
            self._render_student_row(original_num, name, active, t)

    def _render_empty_welcome(self, t):
        welcome_frame = ctk.CTkFrame(self.roster_scroll, fg_color=t["bg_card"], corner_radius=RADIUS_CARD,
                                     border_width=1, border_color=t["border"])
        welcome_frame.pack(fill="x", pady=(8, 0))

        ctk.CTkLabel(
            welcome_frame, text="İlk sınıfınızı ekleyin", font=font(18, bold=True),
            text_color=t["text_primary"],
        ).pack(padx=24, pady=(24, 4), anchor="w")

        ctk.CTkLabel(
            welcome_frame,
            text="Sınıfı ekledikten sonra e-Okul ya da Excel listenizi \"Toplu ekle\" ile yapıştırabilirsiniz.",
            font=font(14),
            text_color=t["text_secondary"],
            justify="left",
        ).pack(padx=24, pady=(0, 16), anchor="w")

        b = button(welcome_frame, "+ Sınıf ekle", command=self._prompt_add_class, theme_manager=self.tm, width=150)
        b.pack(padx=24, pady=(0, 24), anchor="w")

    def _render_student_row(self, original_num, name, active_class, t):
        status = self.dm.get_student_status(name, active_class)
        is_remaining = status == "remaining"

        row = ctk.CTkFrame(
            self.roster_scroll, fg_color=t["bg_card"], corner_radius=RADIUS_BUTTON, border_width=1,
            border_color=t["border"], height=ROW_HEIGHT + 4,
        )
        row.pack(fill="x", padx=(0, 6), pady=3)
        row.pack_propagate(False)

        ctk.CTkLabel(row, text=str(original_num), width=30, font=font(13), text_color=t["text_muted"],
                     anchor="e").pack(side="left", padx=(12, 8))
        # Sağdakiler önce yerleşir; ad kalan alanı alır, sığmazsa kısalır (durum ve Sil hep görünür)
        ctk.CTkButton(
            row,
            text="Sil",
            width=48,
            height=32,
            corner_radius=RADIUS_BUTTON,
            font=font(13),
            fg_color="transparent",
            hover_color=t["danger_bg"],
            text_color=t["text_secondary"],
            command=lambda s=name: self._delete_student(s),
        ).pack(side="right", padx=(4, 8))

        status_chip(row, status, t, command=lambda s=name: self._cycle_student_status(s)).pack(side="right", padx=4)

        name_lbl = ctk.CTkLabel(
            row,
            text=ellipsize(name, 40),
            font=font(15, bold=is_remaining),
            text_color=t["text_primary"] if is_remaining else t["text_secondary"],
            anchor="w",
            width=1,
        )
        name_lbl.pack(side="left", fill="x", expand=True)
        name_lbl.bind("<Configure>", lambda _e, lbl=name_lbl, full=name: self._fit_name(lbl, full, lbl.winfo_width()), add="+")

    @staticmethod
    def _fit_name(label, full, width_px):
        """Satırdaki adı, etiketin gerçek genişliğine sığacak kadar kısaltır."""
        try:
            # İçteki tk etiketi ölçeklenmiş yazıyı taşır; ölçüm gerçek piksel olur
            inner = getattr(label, "_label", None)
            measure = tkfont.Font(root=label, font=inner.cget("font")).measure if inner else label.cget("font").measure
            fitted = fit_text(full, measure, max(20, width_px - 4))
            if label.cget("text") != fitted:
                label.configure(text=fitted)
        except Exception:
            pass

    # =========================================================================
    # SINIF VE ÖĞRENCİ İŞLEMLERİ
    # =========================================================================
    def _prompt_add_class(self):
        dialog = ctk.CTkInputDialog(text="Sınıfın adı (örnek: 9-A)", title="Sınıf ekle")
        name = dialog.get_input()
        if name:
            success, msg = self.dm.add_class(name)
            if success:
                self.refresh_all()
            else:
                messagebox.showerror("Sınıf eklenemedi", msg)

    def _prompt_rename_class(self):
        active = self.dm.get_active_class()
        if not active:
            messagebox.showinfo("Sınıf seçilmedi", "Önce soldan bir sınıf seçin.")
            return
        dialog = ctk.CTkInputDialog(text=f"{active} sınıfının yeni adı", title="Sınıfın adını değiştir")
        new_name = dialog.get_input()
        if new_name:
            success, msg = self.dm.rename_class(active, new_name)
            if success:
                self.refresh_all()
            else:
                messagebox.showerror("Ad değiştirilemedi", msg)

    def _confirm_delete_class(self):
        active = self.dm.get_active_class()
        if active and messagebox.askyesno(
            "Sınıfı sil", f"{active} sınıfı ve öğrenci listesi silinsin mi?\n\nBu işlem geri alınamaz."
        ):
            self.dm.delete_class(active)
            self.refresh_all()

    def _add_single_student(self):
        if not self.dm.get_active_class():
            messagebox.showinfo("Sınıf yok", "Önce bir sınıf ekleyin.")
            return

        name = self.single_entry.get().strip()
        if not name:
            return
        success, msg = self.dm.add_student(name)
        if success:
            self.single_entry.delete(0, "end")
            self.refresh_all()
        else:
            messagebox.showwarning("Öğrenci eklenemedi", msg)

    def _delete_student(self, student_name):
        if not messagebox.askyesno(
            "Öğrenciyi sil",
            f"{student_name} listeden ve seçim kayıtlarından silinsin mi?\n\nBu işlem geri alınamaz.",
            parent=self,
        ):
            return
        self.dm.remove_student(student_name)
        self.refresh_all()

    def _cycle_student_status(self, student_name):
        self.dm.cycle_student_status(student_name)
        self.refresh_all()

    def _confirm_clear_roster(self):
        active = self.dm.get_active_class()
        if active and messagebox.askyesno(
            "Listeyi temizle",
            f"{active} sınıfındaki bütün öğrenciler silinsin mi?\n\nBu işlem geri alınamaz.",
        ):
            self.dm.set_students_list([])
            self.refresh_all()

    def _confirm_reset_cycle(self):
        active = self.dm.get_active_class()
        if active and messagebox.askyesno(
            "Seçimleri sıfırla",
            f"{active} sınıfında söz sırası baştan başlasın mı?",
        ):
            self.dm.reset_picked()
            self.refresh_all()

    # =========================================================================
    # DİYALOGLAR (Söz alanlar ve toplu ekleme)
    # =========================================================================
    def _create_modal(self, title, width, height):
        t = self.tm.get_theme()
        modal = ctk.CTkToplevel(self)
        modal.title(title)
        modal.resizable(False, False)
        modal.configure(fg_color=t["bg_main"])
        modal.grab_set()
        center_window(modal, width, height)
        return modal, t

    def _modal_button(self, parent, text, kind, command, t, **kw):
        colors = {k: kw.pop(k) for k in ("fg_color", "hover_color", "text_color") if k in kw}
        kw.setdefault("height", 40)
        b = button(parent, text, kind=kind, command=command, theme_manager=self.tm, **kw)
        if colors:
            b.configure(**colors)
        return b

    def _open_history_dialog(self):
        active = self.dm.get_active_class()
        if not active:
            messagebox.showinfo("Sınıf seçilmedi", "Önce soldan bir sınıf seçin.")
            return

        history = self.dm.get_history(active)
        modal, t = self._create_modal(f"Söz alanlar · {active}", 460, 520)

        ctk.CTkLabel(
            modal, text="Söz alanlar", font=font(20, weight="extrabold"), text_color=t["text_primary"],
        ).pack(padx=24, pady=(22, 0), anchor="w")
        ctk.CTkLabel(
            modal, text=f"{active} sınıfında sırayla söz alan öğrenciler", font=font(14),
            text_color=t["text_secondary"],
        ).pack(padx=24, pady=(0, 12), anchor="w")

        scroll = ctk.CTkScrollableFrame(modal, fg_color=t["bg_main"], corner_radius=0)
        scroll.pack(fill="both", expand=True, padx=20, pady=0)

        if not history:
            ctk.CTkLabel(
                scroll, text="Bu sınıfta henüz kimse söz almadı.", font=font(14), text_color=t["text_secondary"]
            ).pack(pady=40)
        else:
            for idx, item in enumerate(history, 1):
                row = ctk.CTkFrame(scroll, fg_color=t["bg_card"], height=ROW_HEIGHT, corner_radius=RADIUS_BUTTON,
                                   border_width=1, border_color=t["border"])
                row.pack(fill="x", pady=3, padx=(0, 4))
                row.pack_propagate(False)

                ctk.CTkLabel(row, text=str(idx), width=28, font=font(13), text_color=t["text_muted"],
                             anchor="e").pack(side="left", padx=(10, 8))
                ctk.CTkLabel(row, text=ellipsize(item.get("student", ""), 30), font=font(15, bold=True),
                             text_color=t["text_primary"]).pack(side="left")
                ctk.CTkLabel(row, text=item.get("timestamp", ""), font=font(13),
                             text_color=t["text_secondary"]).pack(side="right", padx=12)

        btn_bar = ctk.CTkFrame(modal, fg_color="transparent")
        btn_bar.pack(fill="x", padx=24, pady=(12, 20))

        def _clear_h():
            if not messagebox.askyesno(
                "Geçmişi temizle", f"{active} sınıfının söz alma geçmişi silinsin mi?", parent=modal
            ):
                return
            self.dm.clear_history(active)
            modal.destroy()
            messagebox.showinfo("Geçmiş temizlendi", "Söz alma geçmişi silindi.")

        self._modal_button(btn_bar, "Geçmişi temizle", "quiet", _clear_h, t,
                           text_color=t["danger_text"], hover_color=t["danger_bg"]).pack(side="left")
        self._modal_button(btn_bar, "Kapat", "secondary", modal.destroy, t, width=96).pack(side="right")

    def _open_bulk_paste_dialog(self):
        active = self.dm.get_active_class()
        if not active:
            messagebox.showinfo("Sınıf yok", "Önce bir sınıf ekleyin.")
            return

        modal, t = self._create_modal(f"Toplu ekle · {active}", 560, 540)

        ctk.CTkLabel(
            modal, text="Listeyi yapıştırın", font=font(20, weight="extrabold"), text_color=t["text_primary"],
        ).pack(padx=24, pady=(22, 0), anchor="w")
        ctk.CTkLabel(
            modal,
            text=(
                "e-Okul ya da Excel'den kopyaladığınız listeyi aşağıya yapıştırın.\n"
                "Sıra numaraları ve başlık satırları kendiliğinden ayıklanır."
            ),
            font=font(14),
            text_color=t["text_secondary"],
            justify="left",
        ).pack(padx=24, pady=(2, 12), anchor="w")

        textbox = ctk.CTkTextbox(
            modal,
            height=280,
            font=font(15),
            fg_color=t["input_bg"],
            text_color=t["input_text"],
            corner_radius=RADIUS_BUTTON,
            border_width=1,
            border_color=t["input_border"],
        )
        textbox.pack(fill="both", expand=True, padx=24, pady=0)
        attach_context_menu(textbox, self.tm)

        current_students = self.dm.get_all_students(active)
        if current_students:
            textbox.insert("1.0", "\n".join(current_students))

        tools_row = ctk.CTkFrame(modal, fg_color="transparent")
        tools_row.pack(fill="x", padx=24, pady=(8, 0))
        self._modal_button(tools_row, "Panodan yapıştır", "secondary", lambda: paste_into_widget(textbox), t,
                           height=36).pack(side="left")
        self._modal_button(tools_row, "Temizle", "quiet", lambda: textbox.delete("1.0", "end"), t,
                           height=36, width=80).pack(side="left", padx=6)

        btn_frame = ctk.CTkFrame(modal, fg_color="transparent")
        btn_frame.pack(fill="x", padx=24, pady=(12, 20))

        def _save():
            parsed, duplicates = self.dm.parse_bulk_text_report(textbox.get("1.0", "end"))
            if not parsed:
                self.sound.play_error()
                messagebox.showwarning("Ad bulunamadı", "Yapıştırılan metinde öğrenci adı bulunamadı.", parent=modal)
                return
            old_students = list(self.dm.get_all_students(active))
            removed = [s for s in old_students if s not in parsed]
            if removed or duplicates:
                lines = [f"{active} sınıfının listesi yapıştırılan {len(parsed)} adla değiştirilecek."]
                if removed:
                    preview = ", ".join(removed[:8]) + (" ..." if len(removed) > 8 else "")
                    lines.append(f"\nListeden çıkacak {len(removed)} öğrenci:\n{preview}")
                if duplicates:
                    preview = ", ".join(duplicates[:8])
                    lines.append(
                        f"\nBirden fazla yazılan adlar bir kez eklenecek:\n{preview}\n"
                        "(Aynı adlı iki öğrenciniz varsa soyadı ya da numara ekleyerek ayırın.)"
                    )
                lines.append("\nDevam edilsin mi?")
                if not messagebox.askyesno("Listeyi onaylayın", "\n".join(lines), parent=modal):
                    return
            self.dm.set_students_list(parsed, active)
            self.sound.play_reveal()
            modal.destroy()
            self.refresh_all()
            messagebox.showinfo("Liste güncellendi", f"Sınıf listesi güncellendi: {len(parsed)} öğrenci.")

        self._modal_button(btn_frame, "Kaydet", "primary", _save, t, width=110).pack(side="right", padx=(8, 0))
        self._modal_button(btn_frame, "İptal", "secondary", modal.destroy, t, width=96).pack(side="right")

    # =========================================================================
    # TEMA UYGULAMA
    # =========================================================================
    def apply_theme(self):
        t = self.tm.get_theme()
        try:
            super().apply_theme()
            self._refresh_tab_buttons()
            self.add_class_btn.configure(border_color=t["border"])

            if hasattr(self, "tab_tools"):
                self.tab_tools.apply_theme()
            if hasattr(self, "tab_theme"):
                self.tab_theme.apply_theme()

            self.refresh_classes_sidebar()
            self.refresh_roster()
            self.update_idletasks()
        except Exception:
            pass
