"""
Novaboard - Ayarlar sekmesi.

Tek sütunlu bölümler: Görünüm, Ses, Öğrenci seçme animasyonu, Kalem, Kişiselleştirme, Yedekleme, Uygulama.
Her ayar bir satırdır: solda adı ve kısa açıklaması, sağda kontrolü.
"""
import json
import shutil
from tkinter import filedialog, messagebox

import customtkinter as ctk

from screen_pen import PALETTE, THICKNESS_MAP
from theme_manager import THEMES
from ui_kit import (
    ThemedMixin, font, button, attach_context_menu, normalize_user_family, USER_FAMILIES,
    BTN_SECONDARY, BTN_QUIET, CARD, ENTRY, OPTION_MENU, TEXT_PRIMARY, TEXT_SECONDARY,
    RADIUS_BUTTON, RADIUS_CARD,
)

SCALE_CHOICES = ["Standart", "Büyük (Akıllı Tahta)", "Çok Büyük"]
PAPER_STYLES = ["Kareli Defter", "Çizgili Defter", "Düz Beyaz Kağıt", "Koyu Kara Tahta"]
ANIM_SPEEDS = ["Çok Hızlı", "Hızlı (Önerilen)", "Normal"]

THEME_DESCRIPTIONS = {
    "defter": "Sıcak kâğıt zemin, lacivert ve mercan",
    "sakin": "Beyaz zemin, tek mavi vurgu",
    "karatahta": "Koyu yeşil zemin, tebeşir yazı",
}


class SettingsTab(ThemedMixin, ctk.CTkScrollableFrame):
    def __init__(self, master, data_manager, sound_player, theme_manager, on_restart, on_branding_changed=None):
        super().__init__(master, corner_radius=0)
        self.dm = data_manager
        self.sound = sound_player
        self.tm = theme_manager
        self.on_restart = on_restart
        self.on_branding_changed = on_branding_changed
        self.styled(self, fg_color="bg_main", scrollbar_button_color="border",
                    scrollbar_button_hover_color="text_muted")
        self._dividers = []
        self.theme_cards = []
        self._build()
        self.apply_theme()

    # ------------------------------------------------------------------ yapı
    def _section(self, title):
        self.styled(ctk.CTkLabel(self, text=title, font=font(18, bold=True), anchor="w"), TEXT_PRIMARY).pack(
            fill="x", padx=(2, 8), pady=(18, 8)
        )
        card = self.styled(ctk.CTkFrame(self, corner_radius=RADIUS_CARD, border_width=1), CARD)
        card.pack(fill="x", padx=(0, 8))
        card._rows = 0
        return card

    def _row(self, card, title, description=""):
        """Kartın içine bir ayar satırı ekler; sağdaki kontrol için çerçeve döndürür."""
        if card._rows:
            line = ctk.CTkFrame(card, height=1, corner_radius=0)
            line.pack(fill="x", padx=18)
            self._dividers.append(line)
        card._rows += 1
        row = ctk.CTkFrame(card, fg_color="transparent")
        row.pack(fill="x", padx=18, pady=12)
        text_box = ctk.CTkFrame(row, fg_color="transparent")
        text_box.pack(side="left", fill="x", expand=True)
        self.styled(ctk.CTkLabel(text_box, text=title, font=font(15, bold=True), anchor="w"), TEXT_PRIMARY).pack(
            fill="x"
        )
        if description:
            self.styled(
                ctk.CTkLabel(text_box, text=description, font=font(13), anchor="w", justify="left", wraplength=420),
                TEXT_SECONDARY,
            ).pack(fill="x")
        control = ctk.CTkFrame(row, fg_color="transparent")
        control.pack(side="right")
        return control

    def _option(self, parent, values, current, command, width=190):
        menu = self.styled(
            ctk.CTkOptionMenu(parent, values=values, command=command, width=width, height=40,
                              corner_radius=RADIUS_BUTTON, font=font(14), dropdown_font=font(14)),
            OPTION_MENU,
        )
        menu.set(current)
        menu.pack(side="right")
        return menu

    def _switch(self, parent, is_on, command):
        sw = self.styled(
            ctk.CTkSwitch(parent, text="", command=command, width=52, switch_width=46, switch_height=24),
            progress_color="accent", button_color="bg_card", button_hover_color="bg_card", fg_color="border",
        )
        if is_on:
            sw.select()
        sw.pack(side="right")
        return sw

    def _entry(self, parent, value, width=220):
        e = self.styled(
            ctk.CTkEntry(parent, width=width, height=40, corner_radius=RADIUS_BUTTON, font=font(14)), ENTRY
        )
        e.insert(0, value)
        attach_context_menu(e, self.tm)
        return e

    def _secondary(self, parent, text, command, width=None):
        kw = {"width": width} if width else {}
        b = self.styled(button(parent, text, command=command, height=40, **kw), BTN_SECONDARY)
        return b

    def _build(self):
        # Görünüm
        card = self._section("Görünüm")
        ctrl = self._row(card, "Tema", "Bütün pencerelerin renkleri")
        themes_box = ctk.CTkFrame(card, fg_color="transparent")
        themes_box.pack(fill="x", padx=18, pady=(0, 16))
        ctrl.destroy()
        for tid, th in THEMES.items():
            self._theme_card(themes_box, tid, th)

        ctrl = self._row(card, "Yazı tipi", "Değiştirince program yeniden başlar")
        self.font_family_menu = self._option(
            ctrl, list(USER_FAMILIES), normalize_user_family(self.dm.get_setting("font_family", "Nunito")),
            self._on_font_family_changed,
        )
        ctrl = self._row(card, "Yazı boyutu", "Akıllı tahtada uzaktan okumak için büyütün")
        self.font_scale_menu = self._option(
            ctrl, SCALE_CHOICES, self.dm.get_setting("font_size_scale", "Standart"), self._on_font_scale_changed
        )

        # Ses
        card = self._section("Ses")
        ctrl = self._row(card, "Ses efektleri", "Öğrenci seçilirken ve oyunda çalan sesler")
        self.sound_switch = self._switch(ctrl, self.dm.get_setting("sound_enabled", True), self._toggle_sound)
        ctrl = self._row(card, "Ses düzeyi")
        cur_vol = int(self.dm.get_setting("sound_volume", 75) or 75)
        self.test_sound_btn = self.styled(
            button(ctrl, "Dene", kind="quiet", command=lambda: self.sound.play_reveal(), height=36, width=64),
            BTN_QUIET,
        )
        self.test_sound_btn.pack(side="right", padx=(8, 0))
        self.vol_val_lbl = self.styled(ctk.CTkLabel(ctrl, text=f"%{cur_vol}", width=48, font=font(14, bold=True)),
                                       TEXT_PRIMARY)
        self.vol_val_lbl.pack(side="right")
        self.vol_slider = self.styled(
            ctk.CTkSlider(ctrl, from_=10, to=100, number_of_steps=18, width=200, command=self._on_volume_changed),
            progress_color="accent", button_color="accent", button_hover_color="accent_hover", fg_color="border",
        )
        self.vol_slider.set(cur_vol)
        self.vol_slider.pack(side="right", padx=(0, 8))

        # Öğrenci seçme animasyonu
        card = self._section("Öğrenci seçme animasyonu")
        ctrl = self._row(card, "Defter animasyonu", "Seçilen öğrencinin adı defter yaprağında gösterilir")
        self.paper_anim_switch = self._switch(
            ctrl, self.dm.get_setting("paper_animation_enabled", True), self._toggle_paper_anim
        )
        ctrl = self._row(card, "Yaprak", "Animasyondaki kâğıdın görünümü")
        self.paper_style_menu = self._option(
            ctrl, PAPER_STYLES, self.dm.get_setting("paper_style", "Kareli Defter"),
            lambda c: self.dm.set_setting("paper_style", c),
        )
        ctrl = self._row(card, "Hız")
        self.anim_speed_menu = self._option(
            ctrl, ANIM_SPEEDS, self.dm.get_setting("anim_speed", "Hızlı (Önerilen)"),
            lambda c: self.dm.set_setting("anim_speed", c),
        )
        ctrl = self._row(card, "Yapraktaki yazı", "Öğrenci adının üstünde görünen kısa yazı")
        self.save_badge_btn = self._secondary(ctrl, "Kaydet", self._save_paper_badge_text, width=90)
        self.save_badge_btn.pack(side="right", padx=(8, 0))
        self.badge_text_entry = self._entry(ctrl, self.dm.get_setting("paper_badge_text", "Sıradaki Soru"))
        self.badge_text_entry.pack(side="right")

        # Kalem
        card = self._section("Kalem")
        names = [name for _hex, name in PALETTE]
        hex_by_name = {name: hx for hx, name in PALETTE}
        name_by_hex = {hx: name for hx, name in PALETTE}
        ctrl = self._row(card, "Kalemin rengi", "Kalem açıldığında seçili gelen renk")
        self.pen_color_menu = self._option(
            ctrl, names, name_by_hex.get(self.dm.get_setting("pen_default_color", PALETTE[0][0]), names[0]),
            lambda c: self.dm.set_setting("pen_default_color", hex_by_name.get(c, PALETTE[0][0])), width=150,
        )
        ctrl = self._row(card, "Kalınlık")
        self.pen_thick_menu = self._option(
            ctrl, list(THICKNESS_MAP), self.dm.get_setting("pen_default_thickness", "Orta"),
            lambda c: self.dm.set_setting("pen_default_thickness", c), width=150,
        )
        ctrl = self._row(card, "Panel konumları", "Çekmeceyi ve kalem çubuğunu ilk yerlerine taşır")
        self.reset_hud_pos_btn = self._secondary(ctrl, "Sıfırla", self._reset_hud_positions, width=100)
        self.reset_hud_pos_btn.pack(side="right")

        # Kişiselleştirme
        card = self._section("Kişiselleştirme")
        ctrl = self._row(card, "Başlık", "Sol üstte görünen ad (okulunuzun ya da sizin adınız)")
        self.custom_title_entry = self._entry(ctrl, self.dm.get_setting("app_custom_title", "Novaboard"))
        self.custom_title_entry.pack(side="right")
        ctrl = self._row(card, "Alt başlık", "Başlığın altındaki kısa yazı (branşınız gibi)")
        sub = self.dm.get_setting("app_custom_subtitle", "Sınıflarım") or "Sınıflarım"
        if sub in ("Sınıf Listesi", "Sınıf Yönetimi"):
            sub = "Sınıflarım"
        self.custom_sub_entry = self._entry(ctrl, sub)
        self.custom_sub_entry.pack(side="right")
        ctrl = self._row(card, "")
        self.save_brand_btn = self._secondary(ctrl, "Başlığı kaydet", self._save_custom_branding)
        self.save_brand_btn.pack(side="right")

        # Yedekleme
        card = self._section("Yedekleme")
        ctrl = self._row(card, "Yedek al", "Sınıflar, öğrenciler, kelimeler ve ayarlar tek dosyaya kaydedilir")
        self.export_backup_btn = self._secondary(ctrl, "Yedek al", self._export_data_backup, width=120)
        self.export_backup_btn.pack(side="right")
        ctrl = self._row(card, "Yedekten yükle", "Şu anki verilerin bir kopyası saklanır, sonra yedek yüklenir")
        self.import_backup_btn = self._secondary(ctrl, "Yedek seç", self._import_data_backup, width=120)
        self.import_backup_btn.pack(side="right")

        # Uygulama
        card = self._section("Uygulama")
        ctrl = self._row(card, "Yeniden başlat", "Bir şey ters giderse programı kapatıp yeniden açar")
        self.restart_btn = self._secondary(ctrl, "Yeniden başlat", self.on_restart)
        self.restart_btn.pack(side="right")
        ctk.CTkFrame(self, height=24, fg_color="transparent").pack()

    def _theme_card(self, parent, tid, th):
        """Temanın küçük bir önizlemesi: zemin, kart şeridi ve ana eylem rengi."""
        outer = ctk.CTkFrame(parent, fg_color="transparent", cursor="hand2")
        outer.pack(side="left", padx=(0, 14))
        preview = ctk.CTkFrame(outer, width=170, height=100, corner_radius=RADIUS_CARD, fg_color=th["bg_main"],
                               border_width=1, border_color=th["border"], cursor="hand2")
        preview.pack()
        preview.pack_propagate(False)
        strip = ctk.CTkFrame(preview, height=30, corner_radius=8, fg_color=th["bg_card"], border_width=1,
                             border_color=th["border"], cursor="hand2")
        strip.pack(fill="x", padx=14, pady=(16, 8))
        line = ctk.CTkFrame(strip, width=60, height=8, corner_radius=4, fg_color=th["text_primary"],
                            cursor="hand2")
        line.place(x=10, rely=0.5, anchor="w")
        chip = ctk.CTkFrame(preview, width=56, height=20, corner_radius=8, fg_color=th["action"], cursor="hand2")
        chip.pack(anchor="e", padx=14)
        name = self.styled(ctk.CTkLabel(outer, text=th["name"], font=font(14, bold=True), anchor="w",
                                        cursor="hand2"), TEXT_PRIMARY)
        name.pack(fill="x", pady=(6, 0))
        desc = self.styled(ctk.CTkLabel(outer, text=THEME_DESCRIPTIONS.get(tid, ""), font=font(12), anchor="w",
                                        cursor="hand2"), TEXT_SECONDARY)
        desc.pack(fill="x")
        for w in (outer, preview, strip, line, chip, name, desc):
            w.bind("<Button-1>", lambda _e, t=tid: self.tm.set_theme(t))
        self.theme_cards.append((tid, preview))

    # ------------------------------------------------------------------ tema
    def apply_theme(self):
        super().apply_theme()
        t = self.tm.get_theme()
        for line in self._dividers:
            if line.winfo_exists():
                line.configure(fg_color=t["border"])
        active = self.tm.get_current_theme_id()
        for tid, preview in self.theme_cards:
            if preview.winfo_exists():
                is_active = tid == active
                preview.configure(border_width=3 if is_active else 1,
                                  border_color=t["accent"] if is_active else THEMES[tid]["border"])

    # ------------------------------------------------------------------ eylemler
    def _toggle_paper_anim(self):
        self.dm.set_setting("paper_animation_enabled", bool(self.paper_anim_switch.get()))

    def _toggle_sound(self):
        self.dm.set_setting("sound_enabled", bool(self.sound_switch.get()))

    def _on_volume_changed(self, val):
        v = int(round(float(val)))
        self.vol_val_lbl.configure(text=f"%{v}")
        if hasattr(self.sound, "set_volume"):
            self.sound.set_volume(v)

    def _save_paper_badge_text(self):
        txt = self.badge_text_entry.get().strip() or "Sıradaki Soru"
        self.dm.set_setting("paper_badge_text", txt)
        self.sound.play_reveal()
        messagebox.showinfo("Kaydedildi", "Yapraktaki yazı kaydedildi.")

    def _save_custom_branding(self):
        t_val = self.custom_title_entry.get().strip() or "Novaboard"
        s_val = self.custom_sub_entry.get().strip() or "Sınıflarım"
        self.dm.set_setting("app_custom_title", t_val)
        self.dm.set_setting("app_custom_subtitle", s_val)
        if self.on_branding_changed:
            self.on_branding_changed(t_val, s_val)
        self.sound.play_reveal()
        messagebox.showinfo("Kaydedildi", "Başlık kaydedildi.")

    def _reset_hud_positions(self):
        for key in ("drawer_pos_x", "drawer_pos_y", "pen_pos_x", "pen_pos_y"):
            self.dm.set_setting(key, None)
        self.sound.play_reveal()
        messagebox.showinfo("Sıfırlandı", "Çekmece ve kalem çubuğu ilk yerlerine dönecek.")

    def _export_data_backup(self):
        save_path = filedialog.asksaveasfilename(
            parent=self,
            title="Yedeği kaydet",
            initialfile="Novaboard_Yedek.json",
            defaultextension=".json",
            filetypes=[("Novaboard yedeği", "*.json")],
        )
        if save_path:
            try:
                self.dm.save_data()
                shutil.copy2(self.dm.file_path, save_path)
                self.sound.play_reveal()
                messagebox.showinfo("Yedek alındı", f"Bütün verileriniz kaydedildi:\n{save_path}")
            except Exception as e:
                messagebox.showerror("Yedek alınamadı", f"Dosya kaydedilemedi: {e}")

    def _import_data_backup(self):
        open_path = filedialog.askopenfilename(
            parent=self,
            title="Yedek dosyasını seçin",
            filetypes=[("Novaboard yedeği", "*.json")],
        )
        if not open_path:
            return
        try:
            with open(open_path, "r", encoding="utf-8") as f:
                loaded = json.load(f)
            if not self.dm.is_valid_data(loaded):
                messagebox.showwarning("Bu dosya bir yedek değil", "Seçilen dosya bir Novaboard yedeği değil.")
                return
            class_count = len(loaded.get("classes", {}))
            if not messagebox.askyesno(
                "Yedeği yükle",
                f"Yedekte {class_count} sınıf var. Şu anki bütün sınıf, öğrenci ve ayarlarınızın yerine "
                "bu yedek geçecek.\n\nŞu anki verilerinizin bir kopyası saklanacak. Devam edilsin mi?",
                parent=self,
            ):
                return
            safety_path = self.dm.replace_all_data(loaded)
            self.sound.play_reveal()
            messagebox.showinfo(
                "Yedek yüklendi",
                f"Yedek yüklendi.\n\nÖnceki verilerinizin kopyası:\n{safety_path}\n\nProgram yeniden başlıyor.",
            )
            self.on_restart()
        except Exception as e:
            messagebox.showerror("Yedek yüklenemedi", f"Dosya okunamadı: {e}")

    def _on_font_family_changed(self, choice):
        if choice != normalize_user_family(self.dm.get_setting("font_family", "Nunito")):
            self.dm.set_setting("font_family", choice)
            self.on_restart()

    def _on_font_scale_changed(self, choice):
        if choice != self.dm.get_setting("font_size_scale", "Standart"):
            self.dm.set_setting("font_size_scale", choice)
            self.on_restart()
