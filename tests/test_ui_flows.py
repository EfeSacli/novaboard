"""Gerçek pencerelerle arayüz akış testleri (ekran yoksa atlanır).

Çalıştırma:  python -m unittest discover -s tests
"""
import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

LONG_NAME = "MEHMET ALİ ABDURRAHMANOĞLU KARADENİZLİOĞULLARI"


def _pump(widget, n=6):
    for _ in range(n):
        widget.update()


class UiFlowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._dir = tempfile.mkdtemp(prefix="novaboard_ui_test_")
        cls._saved = {k: os.environ.get(k) for k in ("APPDATA", "XDG_CONFIG_HOME")}
        os.environ["APPDATA"] = cls._dir
        os.environ["XDG_CONFIG_HOME"] = cls._dir
        try:
            import tkinter
            tkinter.Tk().destroy()
        except Exception as exc:  # ekran yok (ör. başsız Linux)
            raise unittest.SkipTest(f"ekran yok: {exc}")

        import auto_updater
        auto_updater.AutoUpdater.schedule_check = lambda self, delay_ms=0: None
        import data_manager
        dm = data_manager.DataManager()
        dm.set_setting("paper_animation_enabled", False)
        dm.add_class("6-B")
        dm.set_students_list(["Ayşe Yılmaz", LONG_NAME, "Can Demir"])
        dm.save_data()

        import app
        cls.app = app.NovaboardApp()
        cls.mw = cls.app.main_window
        cls.mw.geometry("780x620")
        cls.mw.deiconify()
        _pump(cls.mw, 10)

    @classmethod
    def tearDownClass(cls):
        try:
            cls.app.theme_mgr.set_theme("defter")
            cls.mw.destroy()
        except Exception:
            pass
        for k, v in cls._saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        shutil.rmtree(cls._dir, ignore_errors=True)

    def setUp(self):
        self.app.theme_mgr.set_theme("defter")
        _pump(self.mw)

    def test_each_main_tab_button_shows_its_tab(self):
        import main_window
        tabs = (self.mw.tab_roster, self.mw.tab_tools, self.mw.tab_theme)
        for label, tab in zip(main_window.MAIN_TABS, tabs):
            self.mw.tab_buttons[label].invoke()
            _pump(self.mw)
            self.assertTrue(tab.winfo_ismapped(), label)
            self.assertEqual(self.mw._active_tab, label)
        self.mw.tab_buttons[main_window.MAIN_TABS[0]].invoke()

    def test_long_name_keeps_status_and_delete_visible(self):
        import main_window
        self.mw.tab_buttons[main_window.MAIN_TABS[0]].invoke()
        self.mw.refresh_roster()
        _pump(self.mw, 10)
        rows = [w for w in self.mw.roster_scroll.winfo_children() if w.winfo_children()]
        found = False
        for row in rows:
            kids = row.winfo_children()
            texts = [getattr(k, "cget", lambda _o: "")("text") if hasattr(k, "_text_label") or
                     k.__class__.__name__ in ("CTkLabel", "CTkButton") else "" for k in kids]
            if not any(LONG_NAME[:10] in str(t) for t in texts):
                continue
            found = True
            name = kids[[i for i, t in enumerate(texts) if LONG_NAME[:10] in str(t)][0]]
            sil = kids[[i for i, t in enumerate(texts) if t == "Sil"][0]]
            name_right = name.winfo_x() + name.winfo_width()
            others = [k for k in kids if k is not name and k.winfo_x() > name.winfo_x()]
            self.assertTrue(sil.winfo_ismapped())
            self.assertLessEqual(sil.winfo_x() + sil.winfo_width(), row.winfo_width())
            for k in others:
                self.assertLessEqual(name_right, k.winfo_x(), "ad sağdaki öğenin üstüne biniyor")
        self.assertTrue(found, "uzun adlı satır bulunamadı")

    def _vocab(self):
        import main_window
        self.mw.tab_buttons[main_window.MAIN_TABS[1]].invoke()
        tools = self.mw.tab_tools
        tools._on_tab_changed("Kelime yarışması")
        _pump(self.mw)
        return tools.vocab_frame

    def test_theme_switch_restyles_playing_screen(self):
        vf = self._vocab()
        vf.active_student = "Ayşe Yılmaz"
        vf._start_gameplay_stage()
        _pump(self.mw)
        self.app.theme_mgr.set_theme("karatahta")
        _pump(self.mw)
        t = self.app.theme_mgr.get_theme()
        try:
            self.assertEqual(vf.option_buttons[0].cget("fg_color"), t["bg_card"])
            self.assertEqual(vf.word_label.cget("text_color"), t["text_primary"])
            self.assertEqual(vf.lbl_score.cget("text_color"), t["text_primary"])
            self.assertTrue(vf.is_running, "tema değişimi oyunu sıfırlamamalı")
        finally:
            vf._finish_round()
            vf._show_setup_stage()

    def test_theme_switch_restyles_result_screen(self):
        vf = self._vocab()
        vf.active_student = "Ayşe Yılmaz"
        vf._start_gameplay_stage()
        vf._finish_round()
        _pump(self.mw)
        self.app.theme_mgr.set_theme("karatahta")
        _pump(self.mw)
        self.app.theme_mgr.set_theme("defter")
        _pump(self.mw)
        t = self.app.theme_mgr.get_theme()
        try:
            self.assertEqual(vf.current_stage, "result")
            self.assertEqual(vf.result_name_label.cget("text_color"), t["text_primary"])
            self.assertEqual(vf.result_score_label.cget("text_color"), t["text_primary"])
        finally:
            vf._show_setup_stage()


if __name__ == "__main__":
    unittest.main()
