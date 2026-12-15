import json
import os
import sys
import re
import random
import shutil
from datetime import datetime

# Yeni kurulumda eksik olan ayarlar bu değerlerle tamamlanır.
# (drawer_pos_x / drawer_pos_y çekmece taşındığında ayrıca kaydedilir.)
DEFAULT_SETTINGS = {
    "sound_enabled": True,
    "sound_volume": 75,
    "theme": "defter",
    "custom_bg": "",
    "custom_accent": "",
    "paper_animation_enabled": True,
    "anim_speed": "Hızlı (Önerilen)",
    "paper_style": "Kareli Defter",
    "paper_badge_text": "Sıradaki Soru",
    "app_custom_title": "Novaboard",
    "app_custom_subtitle": "Sınıflarım",
    "pen_default_color": "#ef4444",
    "pen_default_thickness": "Orta",
    "font_family": "Nunito",
    "font_size_scale": "Standart",
    "quick_notes": "",
    "vocab_only_custom": False,
}

CLASS_LIST_KEYS = ("students", "picked", "exempt", "history")

# Toplu liste aktarımında atlanan başlık sözcükleri ve cinsiyet sütunu değerleri
_HEADER_TOKENS = {
    "s.no", "sno", "s no", "sıra", "sira", "sıra no", "sira no", "no", "no.", "numara", "numarası",
    "okul no", "okul numarası", "öğrenci no", "ogrenci no", "adı", "adi", "ad", "soyadı", "soyadi",
    "soyad", "adı soyadı", "adi soyadi", "ad soyad", "ad-soyad", "öğrenci", "ogrenci",
    "öğrencinin", "adı-soyadı", "cinsiyet", "cinsiyeti", "sınıf", "sinif", "şube", "sube",
}
_GENDER_TOKENS = {"k", "e", "kız", "kiz", "erkek", "kadın", "kadin"}


def _is_header_token(text):
    t = (text or "").strip().strip(":").strip().lower()
    return t in _HEADER_TOKENS


def _is_number_token(text):
    t = (text or "").strip().replace(".", "").replace("-", "").replace(")", "").replace(" ", "")
    return t.isdigit()


class DataManager:
    """
    Novaboard - Veri katmanı.
    Sınıfları, öğrencileri, kura durumunu (seçilen / muaf), seçim geçmişini,
    kelime yarışması döngüsünü ve uygulama ayarlarını tek bir JSON dosyasında saklar.

    Dosya konumu:  Windows -> %APPDATA%/Novaboard/novaboard_verileri.json
                   Linux   -> ~/.config/Novaboard/novaboard_verileri.json

    Bir sınıfın JSON yapısı:
        {"students": [...], "picked": [...], "exempt": [...],
         "history": [{"student": ..., "timestamp": "HH:MM:SS"}], "vocab_competed": [...]}
    """

    def __init__(self):
        if sys.platform == "win32":
            base_dir = os.environ.get("APPDATA", os.path.expanduser("~"))
        else:
            base_dir = os.environ.get("XDG_CONFIG_HOME", os.path.expanduser("~/.config"))

        appdata_dir = os.path.join(base_dir, "Novaboard")
        os.makedirs(appdata_dir, exist_ok=True)
        self.file_path = os.path.join(appdata_dir, "novaboard_verileri.json")

        if not os.path.exists(self.file_path):
            self._migrate_legacy_file(base_dir)

        self.data = {"active_class": "", "settings": {}, "classes": {}}
        self.load_data()

    def _migrate_legacy_file(self, base_dir):
        """Eski sürümlerden (Sorufelek / OgrenciSecici / yerel dosya) kalan veriyi yeni konuma kopyalar."""
        script_dir = os.path.dirname(os.path.abspath(__file__))
        candidates = [
            os.path.join(base_dir, "Sorufelek", "sorufelek_verileri.json"),
            os.path.join(script_dir, "sorufelek_verileri.json"),
            os.path.join(base_dir, "OgrenciSecici", "ogrenci_verileri.json"),
            os.path.join(script_dir, "novaboard_verileri.json"),
        ]
        for old_path in candidates:
            if os.path.exists(old_path):
                try:
                    shutil.copy2(old_path, self.file_path)
                    return
                except Exception:
                    pass

    @property
    def backup_path(self):
        return self.file_path + ".bak"

    @staticmethod
    def is_valid_data(loaded):
        """Bir JSON nesnesinin kullanılabilir Novaboard verisi olup olmadığını denetler."""
        if not isinstance(loaded, dict) or not isinstance(loaded.get("classes"), dict):
            return False
        for cdata in loaded["classes"].values():
            if not isinstance(cdata, dict):
                return False
            for key in CLASS_LIST_KEYS:
                if key in cdata and not isinstance(cdata[key], list):
                    return False
        if "settings" in loaded and not isinstance(loaded["settings"], dict):
            return False
        return True

    @staticmethod
    def _read_json(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _quarantine_corrupt_file(self):
        """Okunamayan veri dosyasını silmek yerine tarih damgalı bir kopya olarak kenara alır."""
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        target = os.path.join(os.path.dirname(self.file_path), f"novaboard_verileri.bozuk_{stamp}.json")
        try:
            os.replace(self.file_path, target)
            return target
        except Exception:
            return None

    def load_data(self):
        """
        Veriyi yükler. Ana dosya bozuksa ÜZERİNE YAZMAZ: dosyayı kenara alır ve
        son sağlam yedekten (.bak) geri yükler. Kullanıcıya gösterilecek uyarı
        self.load_warning içinde saklanır.
        """
        self.load_warning = ""
        loaded_ok = False

        if os.path.exists(self.file_path):
            try:
                loaded = self._read_json(self.file_path)
                if not self.is_valid_data(loaded):
                    raise ValueError("Veri yapısı geçersiz")
                self.data = loaded
                loaded_ok = True
            except Exception as e:
                print(f"Veri yükleme hatası: {e}")
                moved_to = self._quarantine_corrupt_file()
                restored = False
                if os.path.exists(self.backup_path):
                    try:
                        backup = self._read_json(self.backup_path)
                        if self.is_valid_data(backup):
                            self.data = backup
                            restored = True
                    except Exception:
                        pass
                kept = f"\nBozuk dosya silinmedi, şuraya taşındı:\n{moved_to}" if moved_to else ""
                if restored:
                    self.load_warning = (
                        "Veri dosyası okunamadı (bozulmuş olabilir). "
                        "Son sağlam yedekten geri yüklendi." + kept
                    )
                else:
                    self.load_warning = (
                        "Veri dosyası okunamadı ve kullanılabilir yedek bulunamadı. "
                        "Boş bir listeyle başlatıldı." + kept
                    )

        # Eksik alanları tamamla
        settings = self.data.setdefault("settings", {})
        for key, value in DEFAULT_SETTINGS.items():
            settings.setdefault(key, value)
        self.data.setdefault("custom_vocabulary", [])
        for cdata in self.data["classes"].values():
            for key in CLASS_LIST_KEYS:
                cdata.setdefault(key, [])

        self.get_active_class()  # geçersiz aktif sınıfı düzeltir
        self.save_data()

        # Sağlam yüklenen veriyi açılış yedeği olarak sakla (bir sonraki bozulmada buradan dönülür)
        if loaded_ok:
            try:
                shutil.copy2(self.file_path, self.backup_path)
            except Exception:
                pass

    def save_data(self):
        """Önce geçici dosyaya yazar, sonra atomik olarak yer değiştirir (yarım kalan yazma veriyi bozmaz)."""
        tmp_path = self.file_path + ".tmp"
        try:
            with open(tmp_path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
                f.flush()
                try:
                    os.fsync(f.fileno())
                except OSError:
                    pass
            os.replace(tmp_path, self.file_path)
        except Exception as e:
            print(f"Veri kaydetme hatası: {e}")
            try:
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)
            except Exception:
                pass

    def replace_all_data(self, new_data):
        """Yedekten geri yükleme: mevcut veriyi önce tarih damgalı bir dosyaya yedekler. Dönüş: yedek yolu."""
        if not self.is_valid_data(new_data):
            raise ValueError("Seçilen dosya geçerli bir Novaboard yedeği değil.")
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safety = os.path.join(os.path.dirname(self.file_path), f"novaboard_verileri.onceki_{stamp}.json")
        self.save_data()
        shutil.copy2(self.file_path, safety)
        self.data = new_data
        self.save_data()
        self.load_data()
        return safety

    def _class(self, class_name=None):
        """Sınıfın veri sözlüğünü döndürür (verilmezse aktif sınıf). Sınıf yoksa None."""
        return self.data["classes"].get(class_name or self.get_active_class())

    # --- Sınıf Yönetimi ---
    def get_class_names(self):
        return sorted(self.data["classes"].keys())

    def get_active_class(self):
        if self.data.get("active_class") not in self.data["classes"]:
            names = self.get_class_names()
            self.data["active_class"] = names[0] if names else ""
        return self.data["active_class"]

    def set_active_class(self, class_name):
        if class_name in self.data["classes"]:
            self.data["active_class"] = class_name
            self.save_data()

    def add_class(self, class_name):
        class_name = class_name.strip()
        if not class_name:
            return False, "Sınıf adı boş bırakılamaz."
        if class_name in self.data["classes"]:
            return False, f"'{class_name}' adına sahip bir sınıf kaydı sistemde zaten mevcuttur."

        self.data["classes"][class_name] = {key: [] for key in CLASS_LIST_KEYS}
        self.data["active_class"] = class_name
        self.save_data()
        return True, "Sınıf kaydı başarıyla oluşturulmuştur."

    def delete_class(self, class_name):
        if class_name not in self.data["classes"]:
            return False
        del self.data["classes"][class_name]
        names = self.get_class_names()
        self.data["active_class"] = names[0] if names else ""
        self.save_data()
        return True

    def rename_class(self, old_name, new_name):
        new_name = new_name.strip()
        if not new_name:
            return False, "Sınıf adı boş bırakılamaz."
        if old_name not in self.data["classes"]:
            return False, "Belirtilen sınıf sistemde bulunamadı."
        if new_name != old_name and new_name in self.data["classes"]:
            return False, f"'{new_name}' adına sahip bir sınıf kaydı zaten mevcuttur."

        self.data["classes"][new_name] = self.data["classes"].pop(old_name)
        if self.data.get("active_class") == old_name:
            self.data["active_class"] = new_name
        self.save_data()
        return True, "Sınıf bilgisi güncellenmiştir."

    # --- Öğrenci Listeleri ---
    def get_all_students(self, class_name=None):
        c = self._class(class_name)
        return c["students"] if c else []

    def get_picked_students(self, class_name=None):
        c = self._class(class_name)
        return c["picked"] if c else []

    def get_exempt_students(self, class_name=None):
        c = self._class(class_name)
        return c["exempt"] if c else []

    def get_remaining_students(self, class_name=None):
        """Henüz seçilmemiş ve muaf olmayan öğrenciler."""
        c = self._class(class_name)
        if not c:
            return []
        excluded = set(c["picked"]) | set(c["exempt"])
        return [s for s in c["students"] if s not in excluded]

    def get_active_students(self, class_name=None):
        """Muaf (devamsız) olmayan tüm öğrenciler."""
        c = self._class(class_name)
        if not c:
            return []
        exempt = set(c["exempt"])
        return [s for s in c["students"] if s not in exempt]

    def add_student(self, student_name, class_name=None):
        c = self._class(class_name)
        student_name = student_name.strip()
        if not student_name or not c:
            return False, "Geçersiz öğrenci kaydı veya sınıf seçimi."
        if student_name in c["students"]:
            return False, f"'{student_name}' isimli öğrenci bu sınıfta kayıtlıdır."

        c["students"].append(student_name)
        self.save_data()
        return True, "Öğrenci kaydı başarıyla eklendi."

    def remove_student(self, student_name, class_name=None):
        c = self._class(class_name)
        if not c:
            return False
        for key in ("students", "picked", "exempt", "vocab_competed"):
            lst = c.get(key)
            if isinstance(lst, list) and student_name in lst:
                lst.remove(student_name)
        self.save_data()
        return True

    def set_students_list(self, students_list, class_name=None):
        """Öğrenci listesini tamamen değiştirir; listede olmayanların seçim/muaf kayıtlarını siler."""
        c = self._class(class_name)
        if not c:
            return False

        unique_students = []
        for s in students_list:
            clean = s.strip()
            if clean and clean not in unique_students:
                unique_students.append(clean)

        c["students"] = unique_students
        existing = set(unique_students)
        c["picked"] = [p for p in c["picked"] if p in existing]
        c["exempt"] = [e for e in c["exempt"] if e in existing]
        c["vocab_competed"] = [v for v in c.get("vocab_competed", []) if v in existing]
        self.save_data()
        return True

    def parse_bulk_text(self, text):
        """e-Okul / Excel'den yapıştırılan metni isim listesine çevirir (bkz. parse_bulk_text_report)."""
        return self.parse_bulk_text_report(text)[0]

    def parse_bulk_text_report(self, text):
        """
        e-Okul / Excel'den yapıştırılan metni isim listesine çevirir.
        - Başlık satırlarını ("S.No", "Adı", "Soyadı", "Cinsiyeti" ...) atlar.
        - Sekmeli satırlarda sayı ve cinsiyet olmayan sütunları birleştirir (Adı + Soyadı).
        - Baştaki sıra numaralarını ("1.", "2-", "3)") siler.
        Dönüş: (isimler, tekrar_eden_isimler)
        """
        parsed = []
        duplicates = []
        for line in (text or "").strip().split("\n"):
            line = line.strip()
            if not line:
                continue

            if "\t" in line:
                parts = [p.strip().strip("\"'") for p in line.split("\t") if p.strip()]
                if parts and all(_is_header_token(p) for p in parts):
                    continue
                name_parts = [
                    p for p in parts
                    if not _is_number_token(p) and p.lower() not in _GENDER_TOKENS
                ]
                if not name_parts:
                    continue
                line = " ".join(name_parts)
            elif _is_header_token(line) or all(_is_header_token(w) for w in line.split()):
                continue

            cleaned = re.sub(r"^\s*\d+[\.\-\)\:\s\t]+", "", line).strip() or line.strip()
            cleaned = re.sub(r"\s+", " ", cleaned.strip("\"'")).strip()
            if not cleaned or _is_number_token(cleaned):
                continue
            if cleaned in parsed:
                if cleaned not in duplicates:
                    duplicates.append(cleaned)
                continue
            parsed.append(cleaned)
        return parsed, duplicates

    # --- Kura (Öğrenci Seçimi) ---
    def pick_random(self, class_name=None):
        """Kalan öğrencilerden birini seçer. Dönüş: (seçilen, liste_bitti_mi)."""
        cname = class_name or self.get_active_class()
        remaining = self.get_remaining_students(cname)
        if not remaining:
            return None, True

        chosen = random.choice(remaining)
        c = self.data["classes"][cname]
        c["picked"].append(chosen)
        c["history"].append({"student": chosen, "timestamp": datetime.now().strftime("%H:%M:%S")})
        self.save_data()
        return chosen, len(remaining) == 1

    def undo_pick(self, class_name=None):
        c = self._class(class_name)
        if not c or not c["picked"]:
            return None
        undone = c["picked"].pop()
        if c["history"] and c["history"][-1].get("student") == undone:
            c["history"].pop()
        self.save_data()
        return undone

    def reset_picked(self, class_name=None):
        c = self._class(class_name)
        if not c:
            return False
        c["picked"] = []
        self.save_data()
        return True

    def cycle_student_status(self, student_name, class_name=None):
        """Durumu sırayla değiştirir: Sırada -> Seçildi -> Muaf -> Sırada."""
        c = self._class(class_name)
        if not c:
            return "remaining"

        if student_name in c["picked"]:
            c["picked"].remove(student_name)
            if student_name not in c["exempt"]:
                c["exempt"].append(student_name)
            new_status = "exempt"
        elif student_name in c["exempt"]:
            c["exempt"].remove(student_name)
            new_status = "remaining"
        else:
            c["picked"].append(student_name)
            new_status = "picked"

        self.save_data()
        return new_status

    def get_student_status(self, student_name, class_name=None):
        c = self._class(class_name)
        if c and student_name in c["picked"]:
            return "picked"
        if c and student_name in c["exempt"]:
            return "exempt"
        return "remaining"

    def get_history(self, class_name=None):
        c = self._class(class_name)
        return c["history"] if c else []

    def clear_history(self, class_name=None):
        c = self._class(class_name)
        if c:
            c["history"] = []
            self.save_data()

    # --- Kelime Yarışması Döngüsü (bir kez yarışan, liste sıfırlanana kadar tekrar çıkmaz) ---
    def get_vocab_competed(self, class_name=None):
        c = self._class(class_name)
        return c.setdefault("vocab_competed", []) if c else []

    def mark_vocab_competed(self, student_name, class_name=None):
        c = self._class(class_name)
        if not c or not student_name:
            return
        competed = c.setdefault("vocab_competed", [])
        if student_name not in competed:
            competed.append(student_name)
            self.save_data()

    def reset_vocab_competed(self, class_name=None):
        c = self._class(class_name)
        if c:
            c["vocab_competed"] = []
            self.save_data()

    # --- Kelime Yarışması Liderlik Tablosu (sınıf bazında kalıcı) ---
    def get_vocab_leaderboard(self, class_name=None):
        c = self._class(class_name)
        records = c.get("vocab_leaderboard", []) if c else []
        return [r for r in records if isinstance(r, dict)]

    def set_vocab_leaderboard(self, records, class_name=None):
        c = self._class(class_name)
        if c is None:
            return
        c["vocab_leaderboard"] = list(records)[:200]
        self.save_data()

    # --- Öğretmen Özel Kelime Havuzu ---
    def get_custom_vocabulary(self):
        return list(self.data.setdefault("custom_vocabulary", []))

    def add_custom_word(self, word: str, correct: str):
        w = (word or "").strip()
        c = (correct or "").strip()
        if not w or not c:
            return False, "Kelime ve doğru şık alanları boş bırakılamaz."
        vocab = self.data.setdefault("custom_vocabulary", [])
        for item in vocab:
            if item.get("word", "").strip().lower() == w.lower():
                item["word"] = w
                item["correct"] = c
                self.save_data()
                return True, f"'{w}' kelimesi güncellendi."
        vocab.append({"word": w, "correct": c})
        self.save_data()
        return True, f"'{w}' kelimesi eklendi."

    def add_bulk_custom_words(self, raw_text: str) -> int:
        vocab = self.data.setdefault("custom_vocabulary", [])
        existing_map = {item.get("word", "").strip().lower(): item for item in vocab}
        added_count = 0
        for line in (raw_text or "").splitlines():
            line = line.strip()
            if not line:
                continue
            parts = None
            for sep in ("\t", " - ", " = ", " : ", "-", "=", ":"):
                if sep in line:
                    sp = line.split(sep, 1)
                    if len(sp) == 2 and sp[0].strip() and sp[1].strip():
                        parts = (sp[0].strip(), sp[1].strip())
                        break
            if not parts:
                continue
            w, c = parts
            key = w.lower()
            if key in existing_map:
                existing_map[key]["word"] = w
                existing_map[key]["correct"] = c
            else:
                new_item = {"word": w, "correct": c}
                vocab.append(new_item)
                existing_map[key] = new_item
            added_count += 1
        if added_count > 0:
            self.save_data()
        return added_count

    def remove_custom_word(self, word: str):
        w_low = (word or "").strip().lower()
        vocab = self.data.setdefault("custom_vocabulary", [])
        before = len(vocab)
        self.data["custom_vocabulary"] = [item for item in vocab if item.get("word", "").strip().lower() != w_low]
        if len(self.data["custom_vocabulary"]) != before:
            self.save_data()
            return True
        return False

    def clear_custom_vocabulary(self):
        self.data["custom_vocabulary"] = []
        self.save_data()

    # --- Ayarlar ---
    def get_setting(self, key, default=None):
        return self.data.get("settings", {}).get(key, default)

    def set_setting(self, key, value):
        self.data.setdefault("settings", {})[key] = value
        self.save_data()
