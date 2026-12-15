"""
Geliştirici aracı: Novaboard ekranlarının görüntüsünü alır (tasarım kontrolü için).

Kullanım:
    python tools/ekran_goruntusu.py --cikti KLASOR [--tema defter|sakin|karatahta] [--olcek 1.0|1.1|1.2]

- Geçici bir veri klasörüyle çalışır; gerçek sınıf listelerine dokunmaz.
- Yalnızca Novaboard pencerelerinin kendi sınırlarını kaydeder. Kayıt anında pencere
  "her zaman üstte" yapılır, böylece başka uygulamaların içeriği görüntüye girmez.
  Masaüstünün tamamının görüntüsü alınmaz.
- Pillow (PIL) gerektirir.
"""
import argparse
import os
import sys
import tempfile
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SCALE_NAMES = {"1.0": "Standart", "1.1": "Büyük (Akıllı Tahta)", "1.2": "Çok Büyük"}
STUDENTS = ["Ayşe Yılmaz", "Can Demir", "Elif Su Kaya", "Mehmet Ali Abdurrahmanoğlu Karadenizli",
            "Zeynep Arslan", "Emir Çelik"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cikti", required=True)
    ap.add_argument("--tema", default="defter")
    ap.add_argument("--olcek", default="1.0", choices=sorted(SCALE_NAMES))
    args = ap.parse_args()
    out = os.path.abspath(args.cikti)
    os.makedirs(out, exist_ok=True)

    os.environ["APPDATA"] = tempfile.mkdtemp(prefix="novaboard_shot_")
    sys.path.insert(0, ROOT)
    os.chdir(ROOT)

    from PIL import ImageGrab
    import data_manager
    import auto_updater
    auto_updater.AutoUpdater.schedule_check = lambda self, delay_ms=0: None

    dm = data_manager.DataManager()
    dm.set_setting("theme", args.tema)
    dm.set_setting("font_size_scale", SCALE_NAMES[args.olcek])
    dm.add_class("6-B")
    dm.set_students_list(STUDENTS)
    dm.cycle_student_status("Can Demir")
    dm.save_data()

    import app
    a = app.NovaboardApp()
    mw = a.main_window
    errors = []
    mw.report_callback_exception = lambda *e: errors.append("".join(traceback.format_exception(*e)))
    prefix = f"{args.tema}_{args.olcek}_"

    def grab(name, win):
        try:
            win.attributes("-topmost", True)
            win.lift()
            win.update()
            x, y = win.winfo_rootx(), win.winfo_rooty()
            w, h = win.winfo_width(), win.winfo_height()
            ImageGrab.grab((x, y, x + w, y + h), all_screens=True).save(os.path.join(out, prefix + name + ".png"))
            win.attributes("-topmost", False)
        except Exception:
            errors.append(traceback.format_exc())

    steps = []

    def main_tab(label):
        def run():
            mw.deiconify()
            mw._on_main_tab_changed(label)
        return run

    def tool_tab(label):
        def run():
            mw._on_main_tab_changed("Öğretmen Araçları")
            mw.tab_tools._on_tab_changed(label)
            if "Grup" in label:
                mw.tab_tools._generate_random_groups()
        return run

    steps += [(main_tab("Sınıf Listesi"), "1_sinif_listesi", lambda: mw)]
    for i, label in enumerate(["Ders Sayacı", "Grup Oluşturucu", "Kelime Yarışması", "Ders Notları"]):
        steps.append((tool_tab(label), f"2_arac_{i + 1}", lambda: mw))
    def vocab(action):
        def run():
            tool_tab("Kelime Yarışması")()
            action(mw.tab_tools.vocab_frame)
        return run

    steps.append((vocab(lambda v: v._confirm_setup_and_pick_student()), "2_arac_3b_ogrenci", lambda: mw))
    steps.append((vocab(lambda v: v._start_gameplay_stage()), "2_arac_3c_oyun", lambda: mw))
    steps.append((vocab(lambda v: v._on_option_clicked(0)), "2_arac_3d_cevap", lambda: mw))
    steps.append((vocab(lambda v: v._finish_round()), "2_arac_3e_sonuc", lambda: mw))
    steps.append((main_tab("Ayarlar"), "3_ayarlar", lambda: mw))
    steps.append((a.show_drawer_mode, "4_cekmece", lambda: a.drawer_hud))
    steps.append((a.toggle_screen_pen, "5_kalem_cubugu", lambda: a.screen_pen))

    def popover(name, btn_attr):
        def run():
            sp = a.screen_pen
            sp.close_popover()
            sp.toggle_popover(name, getattr(sp, btn_attr) if isinstance(btn_attr, str) else btn_attr(sp))
        return run

    steps.append((popover("palette", "palette_btn"), "5b_renk", lambda: a.screen_pen.popover))
    steps.append((popover("board", "board_btn"), "5c_tahta", lambda: a.screen_pen.popover))
    steps.append((popover("shapes", lambda sp: sp.tool_buttons["shapes"]), "5d_sekiller", lambda: a.screen_pen.popover))
    steps.append((popover("eraser", lambda sp: sp.tool_buttons["eraser"]), "5e_silgi", lambda: a.screen_pen.popover))

    def run_step(i=0):
        if i >= len(steps):
            print("hata sayısı:", len(errors))
            for e in errors:
                print(e)
            print("kaydedildi:", out)
            try:
                a.screen_pen.clear_all()
            except Exception:
                pass
            a.on_main_close()
            return
        action, name, target = steps[i]
        try:
            action()
        except Exception:
            errors.append(f"{name}: " + traceback.format_exc())
        mw.after(900, lambda: (grab(name, target()), mw.after(150, lambda: run_step(i + 1))))

    mw.after(1500, run_step)
    a.run()


if __name__ == "__main__":
    main()
