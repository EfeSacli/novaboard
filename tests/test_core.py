"""
Novaboard çekirdek mantık testleri (arayüz açmadan çalışır).

Çalıştırma:  python -m unittest discover -s tests
"""
import json
import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import data_manager  # noqa: E402
import vocabulary_data as vd  # noqa: E402
from auto_updater import _asset_sha256, _select_best_asset, is_newer_version, parse_version_tuple  # noqa: E402


class _TempAppData:
    """DataManager'ı geçici bir APPDATA / XDG_CONFIG_HOME klasöründe çalıştırır."""

    def __enter__(self):
        self.dir = tempfile.mkdtemp(prefix="novaboard_test_")
        self._saved = {k: os.environ.get(k) for k in ("APPDATA", "XDG_CONFIG_HOME")}
        os.environ["APPDATA"] = self.dir
        os.environ["XDG_CONFIG_HOME"] = self.dir
        return self.dir

    def __exit__(self, *exc):
        for k, v in self._saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        shutil.rmtree(self.dir, ignore_errors=True)


class DataSafetyTests(unittest.TestCase):
    def test_corrupt_file_is_not_overwritten_and_backup_restored(self):
        with _TempAppData():
            dm = data_manager.DataManager()
            dm.add_class("9-A")
            dm.set_students_list(["Ayşe Yılmaz", "Can Demir"])
            data_manager.DataManager()  # ikinci açılış: sağlam veri .bak olarak saklanır

            with open(dm.file_path, "w", encoding="utf-8") as f:
                f.write('{"classes": {"9-A": ')  # yarım kalmış yazma

            dm3 = data_manager.DataManager()
            self.assertEqual(dm3.get_all_students("9-A"), ["Ayşe Yılmaz", "Can Demir"])
            self.assertIn("yedekten", dm3.load_warning)
            folder = os.path.dirname(dm3.file_path)
            self.assertTrue(any(n.startswith("novaboard_verileri.bozuk_") for n in os.listdir(folder)))

    def test_corrupt_file_without_backup_is_kept(self):
        with _TempAppData() as base:
            folder = os.path.join(base, "Novaboard")
            os.makedirs(folder, exist_ok=True)
            with open(os.path.join(folder, "novaboard_verileri.json"), "w", encoding="utf-8") as f:
                f.write("{bozuk")
            dm = data_manager.DataManager()
            self.assertEqual(dm.get_class_names(), [])
            self.assertTrue(dm.load_warning)
            self.assertTrue(any(n.startswith("novaboard_verileri.bozuk_") for n in os.listdir(folder)))

    def test_replace_all_data_keeps_previous_copy(self):
        with _TempAppData():
            dm = data_manager.DataManager()
            dm.add_class("5-B")
            safety = dm.replace_all_data({"active_class": "", "settings": {}, "classes": {"7-C": {}}})
            self.assertEqual(dm.get_class_names(), ["7-C"])
            with open(safety, encoding="utf-8") as f:
                self.assertIn("5-B", json.load(f)["classes"])

    def test_invalid_backup_rejected(self):
        self.assertFalse(data_manager.DataManager.is_valid_data({"classes": []}))
        self.assertFalse(data_manager.DataManager.is_valid_data({"classes": {"A": {"students": "x"}}}))
        self.assertTrue(data_manager.DataManager.is_valid_data({"classes": {"A": {"students": []}}}))

    def test_leaderboard_persists_per_class(self):
        with _TempAppData():
            dm = data_manager.DataManager()
            dm.add_class("6-A")
            dm.set_vocab_leaderboard([{"student": "Ali", "score": 30, "correct": 3, "wrong": 0}], "6-A")
            dm2 = data_manager.DataManager()
            self.assertEqual(dm2.get_vocab_leaderboard("6-A")[0]["student"], "Ali")


class BulkParseTests(unittest.TestCase):
    def setUp(self):
        self.parse = data_manager.DataManager.parse_bulk_text_report

    def test_eokul_columns_join_name_and_surname(self):
        text = (
            "S.No\tÖğrenci No\tAdı\tSoyadı\tCinsiyeti\n"
            "1\t123\tAyşe\tYılmaz\tKız\n"
            "2\t456\tMehmet Ali\tKaya\tErkek"
        )
        names, dups = self.parse(None, text)
        self.assertEqual(names, ["Ayşe Yılmaz", "Mehmet Ali Kaya"])
        self.assertEqual(dups, [])

    def test_numbered_plain_list_and_duplicates(self):
        names, dups = self.parse(None, "Adı Soyadı\n1. Ayşe Yılmaz\n2) Can Demir\n3-Elif Su\n4. Ayşe Yılmaz")
        self.assertEqual(names, ["Ayşe Yılmaz", "Can Demir", "Elif Su"])
        self.assertEqual(dups, ["Ayşe Yılmaz"])

    def test_same_first_name_different_surname_kept(self):
        names, _ = self.parse(None, "1\t11\tAyşe\tYılmaz\n2\t12\tAyşe\tKaya")
        self.assertEqual(names, ["Ayşe Yılmaz", "Ayşe Kaya"])


class VocabularyTests(unittest.TestCase):
    def test_unit_words_come_first(self):
        for grade, units in vd.GRADE_UNITS.items():
            for unit in units:
                deck = vd.get_questions_for_selection(grade, unit, "KELİME")
                own_count = sum(1 for q in deck if q.get("own"))
                self.assertGreater(own_count, 0, (grade, unit))
                self.assertTrue(all(q.get("own") for q in deck[:own_count]), (grade, unit))

    def test_every_question_has_four_distinct_options(self):
        for grade in vd.CURRICULUM_DB:
            for mode in ("KELİME", "KALIP"):
                for unit, qs in vd.CURRICULUM_DB[grade][mode].items():
                    for q in qs:
                        opts = [o.lower() for o in q["options"]]
                        self.assertEqual(len(set(opts)), 4, (grade, unit, q["word"]))
                        self.assertEqual(q["options"][0], q["correct"])

    def test_phrase_mode_contains_only_phrases_or_unit_expressions(self):
        for grade in vd.CURRICULUM_DB:
            phrase_words = {en.strip().lower() for en, _ in vd.RAW_PHRASES.get(grade, [])}
            for unit, qs in vd.CURRICULUM_DB[grade]["KALIP"].items():
                for q in qs:
                    self.assertTrue(
                        q["word"].lower() in phrase_words or " " in q["word"], (grade, unit, q["word"])
                    )

    def test_custom_words_are_included_first(self):
        deck = vd.get_questions_for_selection(
            "5", "HEALTH", "KELİME", custom_words=[{"word": "apple", "correct": "elma"}]
        )
        own_and_custom = [q for q in deck if q.get("own") or q["word"] == "apple"]
        self.assertIn("apple", [q["word"] for q in deck[: len(own_and_custom)]])


class UpdaterTests(unittest.TestCase):
    def test_version_compare(self):
        self.assertEqual(parse_version_tuple("v1.3.1"), (1, 3, 1))
        self.assertTrue(is_newer_version("v1.4.0", "1.3.1"))
        self.assertFalse(is_newer_version("v1.3.1", "1.3.1"))

    def test_asset_digest(self):
        self.assertEqual(_asset_sha256({"digest": "sha256:ABC"}), "abc")
        self.assertEqual(_asset_sha256({}), "")

    def test_select_asset_returns_digest(self):
        release = {
            "tag_name": "v9.9.9",
            "assets": [
                {"name": "Novaboard-Windows-Kurulumsuz-v9.9.9.exe", "browser_download_url": "u1", "digest": "sha256:aa"},
                {"name": "Novaboard-Pardus-Kurulumlu-v9.9.9.deb", "browser_download_url": "u2", "digest": "sha256:bb"},
            ],
        }
        url, name, digest = _select_best_asset(release)
        if sys.platform == "win32":
            self.assertEqual((url, digest), ("u1", "aa"))
        else:
            self.assertEqual((url, digest), ("u2", "bb"))


if __name__ == "__main__":
    unittest.main()
