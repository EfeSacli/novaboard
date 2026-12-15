# Novaboard "Defter" Yeniden Tasarımı — Uygulama Planı

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Novaboard'un tüm arayüzünü, işlevlere dokunmadan, "Defter" tasarım diline (sıcak kâğıt zemin, mürekkep lacivert, tek mercan ana eylem, Nunito yazı tipi) geçirmek.

**Architecture:** Görünüm üç katmandan gelir: `theme_manager.py` (renk tokenları ve temalar), `ui_kit.py` (yazı tipi, stil şablonları, ortak bileşenler) ve ekran dosyaları. Önce ilk iki katman yeni dile göre yeniden kurulur, sonra her ekran dosyası bu katmanları kullanacak biçimde elden geçirilir. Tasarım kuralları bir kaynak tarama testiyle (`tests/test_design_rules.py`) korunur: her ekran görevi, kendi dosyasını bu testin kapsamına ekleyerek başlar.

**Tech Stack:** Python 3.7+, CustomTkinter (projeye gömülü `customtkinter/`), Tkinter Canvas, unittest.

**Spec:** `docs/superpowers/specs/2026-12-15-novaboard-defter-tasarim.md`

## Global Constraints

- Python 3.7 uyumlu sözdizimi (Pardus ETAP 19). `:=`, `match`, `list[str]` gibi yeni sözdizimi kullanılmaz.
- Windows 10/11 ve Pardus (X11) aynı kodla çalışır. Platforma özel yollar `sys.platform == "win32"` ile ayrılır.
- Programın işlevleri, veri biçimi ve akışları değişmez. Mevcut 15 test (`python -m unittest discover -s tests`) her görevden sonra geçmelidir.
- Renkler yalnızca tema anahtarlarıyla verilir. İstisnalar: öğrenci avatarları, kalem paleti, tahta zeminleri, simge çizimleri, animasyon kâğıdı.
- Daktilo yazısı (`mono_font`, `Consolas`, `DejaVu Sans Mono`) arayüzde hiçbir yerde kullanılmaz.
- Arayüz metinleri cümle düzenindedir. Tamamı büyük harfli metin yasaktır; istisna, kelime oyununda gösterilen İngilizce içerik.
- Köşe yarıçapı: buton/giriş 12, kart 14, durum etiketi tam yuvarlak. Kenarlık 1 px `border`. Liste satırı ve ana buton yüksekliği 44.
- Yazı ölçeği (px): 24 ekran başlığı (extrabold) · 18 bölüm başlığı (bold) · 15 gövde · 13 küçük · 12 en küçük.
- Her ekranda en fazla bir `BTN_PRIMARY` (mercan).
- Dosyalar LF satır sonuyla, UTF-8 olarak yazılır (`open(..., newline="")`).
- Commit yalnızca kullanıcı isterse yapılır. Görev sonlarındaki "Kontrol noktası" adımı commit değil, test çalıştırmadır.

## Review Focus

1. **Pardus'ta yazı tipi:** `Nunito ExtraBold` gibi adlandırılmış ağırlıklar X11'de yoktur. Beklenen: Windows dışında extrabold/semibold isteği `Nunito` + bold'a düşer, hata vermez. → Görev 2, `test_weight_mapping_non_windows`.
2. **Yazı tipi dosyası eksik/bozuk (paketlemede unutulmuş):** Beklenen: program açılır, sistem yazısına (Windows `Segoe UI`, diğer `DejaVu Sans`) düşer. → Görev 2, `test_missing_font_falls_back`.
3. **Eski temayla kayıtlı kullanıcı** (`"midnight"`, `"lavender"`, bilinmeyen bir değer) ve dolu `custom_bg`/`custom_accent` ayarları: Beklenen: program açılır, eşlenen tema görünür, özel renkler yok sayılır. → Görev 1, `test_legacy_theme_ids_map` ve `test_custom_colors_ignored`.
4. **Çok uzun sınıf veya öğrenci adı** ("Mehmet Ali Abdurrahmanoğlu Karadenizli"): Beklenen: satır taşmaz, ad "…" ile kısalır, durum etiketi ve Sil görünür kalır. → Görev 3, `test_ellipsize`.
5. **Akıllı tahta ölçeği "Çok Büyük" (1.2) ile 1366×768 ekran:** Beklenen: çekmece, kalem çubuğu ve kelime oyunu ana butonu ekranda kalır, kesilmez. → Görev 10'daki ekran görüntüsü betiği bu ölçekte de çalıştırılır ve görüntüler gözle kontrol edilir.

---

## Dosya Yapısı

| Dosya | Sorumluluk | İşlem |
|---|---|---|
| `theme_manager.py` | 3 tema, eski tema eşlemesi, kontrast yardımcıları | Yeniden yaz |
| `ui_kit.py` | Yazı tipi yükleme, `font()`, stil şablonları, ortak bileşenler | Büyük değişiklik |
| `assets/fonts/Nunito[wght].ttf`, `OFL.txt` | Gömülü yazı tipi ve lisansı | Eklendi (indirildi) |
| `app.py` | Yazı tipini yükle, eski CTkFont yamasını sadeleştir | Değiştir |
| `main_window.py` | Kenar çubuğu, sekmeler, sınıf listesi, diyaloglar | Değiştir |
| `settings_tab.py` | Ayarlar sekmesi (`main_window.py`'deki `_setup_theme_tab` buraya taşınır) | Oluştur |
| `teacher_tools.py` | Sayaç, gruplar, notlar | Değiştir |
| `vocabulary_game.py` | Kelime yarışması ekranları | Değiştir |
| `drawer_hud.py` | Öğrenci seçme çekmecesi | Değiştir |
| `screen_pen.py` | Kalem çubuğu, simgeler, açılır paneller | Değiştir |
| `notebook_overlay.py` | Seçim ve tur sıfırlama animasyonları | Değiştir (renk/yazı) |
| `auto_updater.py` | Güncelleme ilerleme penceresi | Değiştir (görünüm) |
| `build_exe.py` | Yazı tipini paketlere ekle | Değiştir |
| `SYSTEM_DESIGN_RULES.md`, `.antigravity/rules.md` | Yeni tasarım kuralları | Yeniden yaz |
| `tests/test_theme.py` | Tema anahtarları, eşleme, kontrast | Oluştur |
| `tests/test_ui_kit.py` | Yazı tipi seçimi, şablon çözümü, kısaltma | Oluştur |
| `tests/test_design_rules.py` | Kaynak tarama: mono yok, BÜYÜK HARF yok, sabit renk yok | Oluştur |
| `tools/ekran_goruntusu.py` | Program pencerelerinin görüntülerini alan geliştirici betiği | Oluştur |

`main_window.py` 1300 satır; ayarlar sekmesi (~370 satır) ayrı dosyaya taşınır. Böylece her görev, bağlamda tutulabilecek büyüklükte bir dosyayla çalışır.

---

### Görev 1: Tema tokenları ve üç tema

**Files:**
- Modify: `theme_manager.py`
- Test: `tests/test_theme.py`

**Interfaces:**
- Produces:
  - `THEMES: dict[str, dict]`, anahtarları `"defter"`, `"sakin"`, `"karatahta"`.
  - `REQUIRED_KEYS: tuple[str, ...]`; her tema tam olarak bu anahtarları içerir.
  - `LEGACY_THEME_MAP: dict[str, str]`
  - `DEFAULT_THEME_ID = "defter"`
  - `contrast_ratio(fg: str, bg: str) -> float`
  - `ThemeManager.get_theme() -> dict`
  - `ThemeManager.set_theme(theme_id: str) -> None`
  - `ThemeManager.theme_choices() -> list[tuple[str, str]]` (kimlik, görünen ad)
  - `ThemeManager.set_custom_colors` ve `reset_custom_colors` kaldırılır.

`REQUIRED_KEYS` iki gruptan oluşur:
- **Bugün kullanılan anahtarlar (korunur):** `id name appearance_mode bg_main bg_sidebar bg_card bg_card_inner bg_hover border text_primary text_secondary text_muted accent accent_hover accent_text input_bg input_border input_text success success_hover success_bg success_text danger danger_hover danger_bg danger_text badge_remaining_bg badge_remaining_text badge_picked_bg badge_picked_text badge_exempt_bg badge_exempt_text`
- **Yeni anahtarlar:** `action action_hover action_text` (mercan ana eylem), `dot_remaining dot_picked dot_exempt`, `paper_line` (notlardaki çizgi rengi).

`accent` artık seçim rengidir (Defter'de lacivert `#1F3A5F`).

- [ ] **Step 1: Write the failing tests**

```python
class ThemeTests(unittest.TestCase):
    def test_three_themes_with_complete_keys(self):
        self.assertEqual(set(THEMES), {"defter", "sakin", "karatahta"})
        for tid, th in THEMES.items():
            self.assertEqual(set(th), set(REQUIRED_KEYS), tid)

    def test_defter_values_from_spec(self):
        d = THEMES["defter"]
        self.assertEqual((d["bg_main"], d["bg_card"], d["border"]), ("#FBF7EF", "#FFFFFF", "#EDE5D4"))
        self.assertEqual((d["text_primary"], d["text_secondary"]), ("#1F2A37", "#6E6452"))
        self.assertEqual((d["accent"], d["action"], d["action_hover"]), ("#1F3A5F", "#C8461F", "#B23C19"))
        self.assertEqual((d["danger_text"], d["danger_bg"]), ("#A8331F", "#FBE9E5"))

    def test_readable_pairs(self):
        pairs = [("text_primary", "bg_main"), ("text_secondary", "bg_main"), ("text_primary", "bg_card"),
                 ("action_text", "action"), ("accent_text", "accent"), ("danger_text", "danger_bg"),
                 ("badge_remaining_text", "badge_remaining_bg"), ("badge_picked_text", "badge_picked_bg"),
                 ("badge_exempt_text", "badge_exempt_bg")]
        for tid, th in THEMES.items():
            for fg, bg in pairs:
                self.assertGreaterEqual(contrast_ratio(th[fg], th[bg]), 4.5, (tid, fg, bg))

    def test_legacy_theme_ids_map(self):
        for old in ("light", "slate_light", "sunset"):
            self.assertEqual(LEGACY_THEME_MAP[old], "defter")
        for old in ("dark", "midnight", "ocean", "lavender", "chalkboard"):
            self.assertEqual(LEGACY_THEME_MAP[old], "karatahta")
        # ThemeManager: "midnight" -> karatahta, "bilinmeyen" -> defter

    def test_custom_colors_ignored(self):
        # Sahte DataManager: theme="light", custom_bg="#000000", custom_accent="#ff00ff"
        # get_theme()["bg_main"] == "#FBF7EF" ve ["accent"] == "#1F3A5F"
```

ThemeManager testlerinde `get_setting`/`set_setting` sağlayan küçük bir sahte sınıf kullanılır. `ctk.set_appearance_mode` çağrısı pencere açmadan çalışır.

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m unittest tests.test_theme -v`
Expected: FAIL (`ImportError: cannot import name 'REQUIRED_KEYS'`)

- [ ] **Step 3: Implement in `theme_manager.py`**

Değerler:
- **Defter:** tasarım belgesindeki tablo. Ek değerler:
  - `bg_sidebar #F5EFE3`, `bg_card_inner #F7F2E8`, `bg_hover #F3ECDD`
  - `input_bg #FFFFFF`, `input_border #E2D8C4`, `input_text #1F2A37`
  - `text_muted #8A7F6C`, `accent_hover #2A4A75`, `accent_text #FFFFFF`, `action_text #FFFFFF`
  - `success #2E9E6A`, `success_hover #268A5B`, `success_bg #E3F4EA`, `success_text #1D6B47`
  - `danger #C2412D`, `danger_hover #A8331F`
  - `paper_line #E8DFCC`
- **Sakin:** zemin `#FFFFFF`, kenar çubuğu `#F5F6F8`, kart `#FFFFFF`, çizgi `#E5E7EB`, mürekkep `#111827`, ikincil `#4B5563`, seçim ve ana eylem `#2457D6` (hover `#1D47B3`).
- **Kara tahta:** zemin `#203A30`, kenar çubuğu `#1A3128`, kart `#294638`, çizgi `#3A5A4B`, yazı `#F4F1E8`, ikincil `#C9D8CF`, seçim ve ana eylem `#F2C94C` (yazı `#2B2410`).

Tüm temalar `test_readable_pairs`'ı geçecek şekilde ayarlanır. `contrast_ratio`, WCAG 2.x göreli parlaklık formülüyle hesaplanır.

`ThemeManager.__init__` tema kimliğini `LEGACY_THEME_MAP` üzerinden eşler, bilinmeyen kimliği `DEFAULT_THEME_ID` yapar ve eşlenen değeri kaydeder. Özel renk kodu (`_custom_*`, `_adjust_brightness`, `_is_light`) silinir.

- [ ] **Step 4: Run tests**

Run: `python -m unittest discover -s tests`
Expected: tümü PASS. `main_window.py`'deki özel renk butonları Görev 5'te kalkacak. O zamana kadar çağrılırlarsa `AttributeError` vermemeleri için `_pick_custom_bg_color` / `_pick_custom_accent_color` / `_reset_colors` bu görevde boş geçici metotlara çevrilir.

- [ ] **Step 5: Kontrol noktası** — `python app.py` açılır, hata yok.

---

### Görev 2: Gömülü Nunito ve `font()` ağırlıkları

**Files:**
- Modify: `ui_kit.py`, `app.py`, `build_exe.py`, `kurulum_pardus.sh`
- Test: `tests/test_ui_kit.py`

**Interfaces:**
- Consumes: `assets/fonts/Nunito[wght].ttf`
- Produces:
  - `FONT_FILE = "assets/fonts/Nunito[wght].ttf"`
  - `load_app_fonts(font_path: str = None) -> str`: yüklenen aile adını (`"Nunito"`) ya da yedek aileyi döndürür ve modül düzeyinde `APP_FONT` değişkenine yazar.
  - `resolve_family(weight: str, base_family: str, platform: str) -> tuple[str, str]`: `(aile, tk_ağırlığı)` döndürür.
  - `font(size: int, bold: bool = False, weight: str = None, **kwargs) -> ctk.CTkFont`, `weight ∈ {"regular", "semibold", "bold", "extrabold"}`; `bold=True` ↔ `weight="bold"`.
  - `mono_font` bu görevde `font`'a yönlendiren bir takma ad olur; Görev 3-9'da kullanım yerleri temizlenir, Görev 10'da silinir.

- [ ] **Step 1: Write the failing tests**

```python
def test_weight_mapping_windows(self):
    self.assertEqual(resolve_family("extrabold", "Nunito", "win32"), ("Nunito ExtraBold", "normal"))
    self.assertEqual(resolve_family("semibold", "Nunito", "win32"), ("Nunito SemiBold", "normal"))
    self.assertEqual(resolve_family("bold", "Nunito", "win32"), ("Nunito", "bold"))
    self.assertEqual(resolve_family("regular", "Nunito", "win32"), ("Nunito", "normal"))

def test_weight_mapping_non_windows(self):
    self.assertEqual(resolve_family("extrabold", "Nunito", "linux"), ("Nunito", "bold"))
    self.assertEqual(resolve_family("semibold", "Nunito", "linux"), ("Nunito", "bold"))

def test_weight_mapping_fallback_family(self):
    self.assertEqual(resolve_family("extrabold", "Segoe UI", "win32"), ("Segoe UI", "bold"))

def test_missing_font_falls_back(self):
    fam = load_app_fonts(os.path.join(tempfile.gettempdir(), "yok.ttf"))
    self.assertEqual(fam, "Segoe UI" if sys.platform == "win32" else "DejaVu Sans")

def test_font_file_is_bundled(self):
    self.assertTrue(os.path.exists(get_resource_path(FONT_FILE)))
```

- [ ] **Step 2: Run** `python -m unittest tests.test_ui_kit -v` → FAIL (`cannot import name 'resolve_family'`).

- [ ] **Step 3: Implement**
  - `load_app_fonts`, `ctk.FontManager.load_font(path)` ile yükler. Dosya yoksa ya da `False` dönerse yedek aileye düşer. Yüklemenin doğrulaması: `tkinter.font.Font(family="Nunito").actual("family") == "Nunito"`. Bu kontrol `tk.Tk()` gerektirdiği için `app.py`'de ana pencere oluşturulduktan hemen sonra çağrılır.
  - `font()`, aile olarak her zaman `APP_FONT` kullanır, ama kullanıcı ayarında farklı bir aile seçilmişse (`font_family` ≠ "Nunito") onu kullanır.
  - `app.py`'deki `CTkFont.__init__` yaması kaldırılır; yerine `ui_kit.set_user_font_family(name: str)` gelir.
  - `font_family` ayarının seçenekleri `["Nunito", "Segoe UI", "Arial", "Tahoma"]` olur. Eski değerler ("Inter", "Consolas", "Roboto") "Nunito"ya eşlenir.
  - `build_exe.py`'de PyInstaller'a `--add-data=assets/fonts;assets/fonts` eklenir. `.deb` ve kurulumsuz zip paketlerine `assets/` klasörü dahil edilir. `kurulum_pardus.sh`'deki `cp` satırına `assets` eklenir.

- [ ] **Step 4: Run** `python -m unittest discover -s tests` → PASS.

- [ ] **Step 5: Kontrol noktası** — `python app.py`: metinler Nunito ile görünür.

---

### Görev 3: Ortak bileşenler ve tasarım kuralı testi

**Files:**
- Modify: `ui_kit.py`
- Create: `tests/test_design_rules.py`
- Test: `tests/test_ui_kit.py`

**Interfaces:**
- Consumes: Görev 1 anahtarları, Görev 2 `font()`.
- Produces (stil şablonları, `resolve()` ile çözülür):
  - `BTN_PRIMARY = {"fg_color": "action", "hover_color": "action_hover", "text_color": "action_text"}`
  - `BTN_SECONDARY = {"fg_color": "bg_card", "hover_color": "bg_hover", "text_color": "text_primary", "border_color": "border"}`
  - `BTN_QUIET = {"fg_color": "transparent", "hover_color": "bg_hover", "text_color": "text_secondary"}`
  - `BTN_DANGER_SOFT = {"fg_color": "danger_bg", "hover_color": "danger_bg", "text_color": "danger_text"}`
  - `BTN_SELECTED = {"fg_color": "accent", "hover_color": "accent_hover", "text_color": "accent_text"}`
  - `CARD`, `ENTRY`, `TEXTBOX`, `OPTION_MENU`, `SEGMENTED`: yeni anahtarlarla güncellenir.
  - `BTN_ACCENT`, `BTN_SUCCESS`, `BTN_INNER`, `BTN_CARD`, `CARD_INNER`, `BTN_DANGER`: Görev 4-9 boyunca geçiş için takma ad olarak kalır, Görev 10'da silinir.
  - `RADIUS_BUTTON = 12`, `RADIUS_CARD = 14`, `ROW_HEIGHT = 44`, `BUTTON_HEIGHT = 44`
  - `button(parent, text, kind="secondary", command=None, theme_manager=None, **kw) -> ctk.CTkButton`, `kind ∈ {"primary", "secondary", "quiet", "danger", "selected"}`
  - `status_chip(parent, status: str, theme: dict, command=None) -> ctk.CTkFrame`, `status ∈ {"remaining", "picked", "exempt"}`. Görünen metinler: "Sırada", "Söz aldı", "Muaf".
  - `ellipsize(text: str, max_chars: int) -> str`
  - `menu_button(parent, items: list[tuple[str, callable]], theme_manager) -> ctk.CTkButton`: "⋯" simgeli; tıklanınca temalı bir `tk.Menu` açar.

- [ ] **Step 1: Write the failing tests**

```python
# tests/test_ui_kit.py
def test_templates_resolve_in_every_theme(self):
    for th in THEMES.values():
        for tpl in (BTN_PRIMARY, BTN_SECONDARY, BTN_QUIET, BTN_DANGER_SOFT, BTN_SELECTED, CARD, ENTRY):
            for v in resolve(tpl, th).values():
                self.assertTrue(v == "transparent" or re.fullmatch(r"#[0-9A-Fa-f]{6}", v), (tpl, v))

def test_ellipsize(self):
    self.assertEqual(ellipsize("Ayşe Yılmaz", 20), "Ayşe Yılmaz")
    self.assertEqual(ellipsize("Mehmet Ali Abdurrahmanoğlu Karadenizli", 20), "Mehmet Ali Abdurrah…")
    self.assertEqual(len(ellipsize("x" * 50, 20)), 20)

# tests/test_design_rules.py
CHECKED_FILES = ["ui_kit.py"]   # Görev 4-9 kendi dosyasını buraya ekler

def test_no_monospace(self):          # "mono_font(", "Consolas", "DejaVu Sans Mono" geçmez
def test_no_all_caps_labels(self):    # text="..." / text=f"..." içinde ≥3 harfli tamamı büyük kelime yok
                                      # (ALLOWED_CAPS = {"PNG", "JSON", "MEB", "TXT"})
def test_no_hex_colors(self):         # HEX_ALLOWED_FILES dışındaki dosyalarda "#rrggbb" yok
                                      # (HEX_ALLOWED_FILES = screen_pen.py, notebook_overlay.py,
                                      #  vocabulary_game.py — yalnızca içerik renkleri için)
```

- [ ] **Step 2: Run** `python -m unittest tests.test_ui_kit tests.test_design_rules -v` → FAIL (yeni adlar tanımlı değil; `ui_kit.py` içinde `Consolas` geçiyor).

- [ ] **Step 3: Implement** — `ui_kit.py`'den `MONO_FAMILY` ve sabit renkler kaldırılır. Bağlam menüsü (`attach_context_menu`) renkleri temadan alır. `menu_button` menüsü `bg_card` / `text_primary` / `bg_hover` ve Nunito 13 kullanır.

- [ ] **Step 4: Run** `python -m unittest discover -s tests` → PASS.

- [ ] **Step 5: Kontrol noktası.**

---

### Görev 4: Ana pencere — kenar çubuğu, sekmeler, sınıf listesi, diyaloglar

**Files:**
- Modify: `main_window.py` (`_setup_sidebar`, `_setup_main_area`, `_setup_roster_tab`, `_create_stat_card` → kaldırılır, `refresh_classes_sidebar`, `refresh_roster`, `_render_empty_welcome`, `_render_student_row`, `_create_modal`, `_open_history_dialog`, `_open_bulk_paste_dialog`, `apply_theme`)
- Modify: `tests/test_design_rules.py` (`CHECKED_FILES += ["main_window.py"]`)

**Interfaces:**
- Consumes: Görev 3 bileşenleri; `ThemeManager.get_theme()`.
- Produces: `MainWindow.log_action(message, latency_ms=None)` imzası korunur (güncelleyici çağırıyor) ama hiçbir şey göstermez. `_update_telemetry_bar` silinir.

- [ ] **Step 1:** `CHECKED_FILES`'a `main_window.py` eklenir. Run `python -m unittest tests.test_design_rules -v` → FAIL (mono_font ve "Sınıflar" başlık kutusu vb.).
- [ ] **Step 2: Kenar çubuğu** (genişlik 240, `bg_sidebar`):
  - "Novaboard" (24 extrabold) ve altında "Sınıflarım" (13, `text_secondary`).
  - Sınıf satırları: seçili olan `BTN_SELECTED`, diğerleri `BTN_QUIET`. Metin "6-B · 6" biçiminde, yükseklik 40.
  - Altta kesik çizgili görünümlü "+ Sınıf ekle" (`BTN_QUIET`, 1 px `border`).
  - "Adı değiştir" ve "Sınıfı sil", sınıf başlığının yanındaki `menu_button` içine taşınır. Kenar çubuğundaki ayrı butonlar kalkar.
- [ ] **Step 3: Üst çubuk.** Solda sekmeler ("Sınıf listesi", "Öğretmen araçları", "Ayarlar"): seçili olan `BTN_SELECTED`, diğerleri `BTN_QUIET`; yükseklik 36. Sağda tek `BTN_PRIMARY` "Derse başla" (`launch_corner_mode`).
  - `_on_main_tab_changed` aynı seçim adlarını küçük harfle de kabul eder; eşleşme `"Sınıf"`, `"Araç"`, `"Ayar"` alt dizgileriyle zaten yapılıyor.
- [ ] **Step 4: Sınıf listesi.**
  - Başlık "6-B" (24 extrabold).
  - Altında tek satır özet: `f"{toplam} öğrenci · {söz_alan}'i söz aldı · {kalan}'i sırada"`. Muaf varsa sonuna `f" · {muaf} muaf"` eklenir.
  - Üç istatistik kutusu kaldırılır.
  - Araç satırı: arama girişi, "Öğrenci adı" girişi ve `BTN_SECONDARY` "Ekle", `BTN_SECONDARY` "Toplu ekle". "Seçimleri sıfırla", "Listeyi temizle" ve "Söz alanlar" (geçmiş) bir `menu_button`'a taşınır.
- [ ] **Step 5: Öğrenci satırı** (`_render_student_row`):
  - `bg_card` zemin, 1 px `border`, yarıçap 12, yükseklik 44.
  - Sıra numarası 13 `text_muted` normal yazı.
  - Ad `ellipsize(name, 40)`: sıradaysa 15 bold `text_primary`; söz aldı ya da muafsa 15 normal `text_secondary`.
  - Sağda `status_chip` (tıklanınca durum değişir) ve `BTN_QUIET` "Sil".
- [ ] **Step 6: Diyaloglar.** `_create_modal` zemini `bg_main`, iç kart `CARD`.
  - Başlık 18 bold.
  - Butonlar sağ altta: `BTN_SECONDARY` "İptal" ve tek `BTN_PRIMARY` ("Kaydet" / "Kapat").
  - Toplu eklemedeki "Panodan yapıştır" `BTN_SECONDARY`, "Temizle" `BTN_QUIET` olur.
  - Metinler cümle düzenine geçer: "Toplu liste aktarımı — 6-B" vb.
- [ ] **Step 7:** Run `python -m unittest discover -s tests` → PASS.
- [ ] **Step 8:** Run `python tools/ekran_goruntusu.py` (Görev 10'da yazılır; o zamana kadar `smoke` betiğiyle `main_window` görüntüsü alınır). Gözle kontrol: tek mercan buton, gri kutu yok, daktilo yazısı yok.

---

### Görev 5: Ayarlar sekmesi

**Files:**
- Create: `settings_tab.py` (`class SettingsTab(ThemedMixin, ctk.CTkScrollableFrame)`)
- Modify: `main_window.py` (`_setup_theme_tab` ve ilgili `_apply_theme` … `_restart_app` yardımcıları taşınır; `MainWindow`, `self.tab_theme = SettingsTab(self.tab_container, self.dm, self.sound, self.tm, on_restart=self._restart_app)` oluşturur)
- Modify: `tests/test_design_rules.py` (`CHECKED_FILES += ["settings_tab.py"]`)

**Interfaces:**
- Consumes: `ThemeManager.theme_choices()`, `ThemeManager.set_theme(theme_id)`, `MainWindow._restart_app()`.
- Produces: `SettingsTab(master, data_manager, sound_player, theme_manager, on_restart: callable)`.

- [ ] **Step 1:** `CHECKED_FILES`'a `settings_tab.py` eklenir → test FAIL (dosya yok).
- [ ] **Step 2:** Bölümler sırayla: "Görünüm", "Ses", "Kalem", "Animasyon", "Kişiselleştirme", "Yedekleme". Her bölüm bir `CARD`.
  - Her ayar bir satır: solda ad (15 bold) ve altında açıklama (13 `text_secondary`), sağda kontrol.
  - Tema seçimi, `theme_choices()` için yan yana üç önizleme kartıyla yapılır. Her kart 160×96; içinde temanın `bg_main` zemini, `bg_card` şeridi ve `action` renkli küçük bir buton taslağı. Altında temanın adı. Seçili kartın kenarlığı 2 px `accent`.
  - Özel zemin/vurgu rengi satırları ve geçici boş metotlar silinir.
  - Diğer ayarlar mevcut davranışıyla taşınır: ses aç/kapat ve düzey, yazı tipi ve ölçek, kalem varsayılanları, kâğıt animasyonu, rozet metni, başlık/alt başlık, konum sıfırlama, yedek al/yükle.
- [ ] **Step 3:** Run `python -m unittest discover -s tests` → PASS.
- [ ] **Step 4: Kontrol noktası:** Ayarlar sekmesinde tema değiştirilir, bütün pencereler (ana pencere, çekmece, kalem) yeni temaya geçer.

---

### Görev 6: Öğretmen araçları — sayaç, gruplar, notlar

**Files:**
- Modify: `teacher_tools.py`
- Modify: `tests/test_design_rules.py` (`CHECKED_FILES += ["teacher_tools.py"]`)

**Interfaces:** Consumes Görev 3 bileşenleri. `TeacherToolsFrame` kurucusu ve `vocab_frame`, `refresh_groups_class_info`, `_autosave_notes` adları korunur.

- [ ] **Step 1:** `CHECKED_FILES` eklemesi → FAIL.
- [ ] **Step 2:** Alt sekmeler Görev 4'teki sekme biçiminde.
  - **Sayaç:** rakamlar `font(96, weight="extrabold")`. Altında hazır süreler (1, 3, 5, 10, 15 dk) `BTN_SECONDARY` hapları ve "+1 dk". Tek `BTN_PRIMARY` (Başlat / Duraklat / Devam et), yanında `BTN_QUIET` "Sıfırla". Durum metni 13 `text_secondary`.
  - **Gruplar:** her grup bir `CARD`. Solunda 6 px genişliğinde renkli şerit; renkler sırayla `accent`, `action`, `success`, `badge_exempt_text` ve tekrar. Başlık "1. grup · 5 öğrenci" (15 bold), adlar 15 normal. "Grupları oluştur" `BTN_PRIMARY`, "Kopyala" `BTN_SECONDARY`.
  - **Notlar:** yazı alanı zemini `bg_card`, satır aralığı 1.5, 15 punto. Açık `paper_line` yatay çizgiler, Tk metin alanının arkasında Canvas ile çizilir; çizilemiyorsa düz `bg_card`. "Kaydet" `BTN_SECONDARY` (otomatik kayıt olduğu için), "Temizle" `BTN_QUIET`.
- [ ] **Step 3:** Run tests → PASS.
- [ ] **Step 4: Kontrol noktası.**

---

### Görev 7: Kelime yarışması

**Files:**
- Modify: `vocabulary_game.py` (`_show_setup_stage`, `_refresh_setup_button_styles`, `_show_avatar_stage`, `_start_gameplay_stage`, `_load_next_question`, `_on_option_clicked`, `_timer_tick`, `_finish_round`, `_render_leaderboard`, `_open_custom_words_modal`, `apply_theme`)
- Modify: `tests/test_design_rules.py` (`CHECKED_FILES += ["vocabulary_game.py"]`)

**Interfaces:** `VocabularyGameFrame` genel adları ve `SCORE_CORRECT` / `SCORE_WRONG_PENALTY` korunur. `AVATAR_PROFILES` içerik rengi olarak dokunulmaz.

- [ ] **Step 1:** `CHECKED_FILES` eklemesi → FAIL ("SÜRELİ", "SÜRESİZ", mono_font).
- [ ] **Step 2: Kurulum.** Tek sütun, numaralı adımlar. Her adım bir `CARD`; başlığında yuvarlak numara rozeti (`accent` zemin, 13 bold). Adımlar:
  1. "Sınıf ve ünite": iki seçim menüsü ve altında "Bu ünitede 16 kelime, sonra tekrar soruları" bilgisi (13 `text_secondary`). Sayı `own` sorulardan hesaplanır.
  2. "Soru türü": "Kelime" / "Kalıp" hapları.
  3. "Süre": "Süreli" / "Süresiz" ve 30/45/60 sn hapları.

  Seçili haplar `BTN_SELECTED`, diğerleri `BTN_SECONDARY`. Altta tek `BTN_PRIMARY` "Öğrenci seç". Puan bilgisi "Doğru +10 · Yanlış −3" (13 `text_secondary`).
- [ ] **Step 3: Oyun ekranı.**
  - İngilizce kelime `font(56, weight="extrabold")` (uzun ifadelerde mevcut kademelendirme korunur).
  - Şıklar 2×2 `BTN_SECONDARY`, yükseklik 64, 17 bold; harf öneki "A" şeklinde, parantez kullanılmaz. Doğru cevap `success_bg` / `success_text`, yanlış cevap `danger_bg` / `danger_text`.
  - Süre çubuğu 8 px yüksek, yuvarlak, `accent`; son 10 saniyede `badge_exempt_text`, son 5 saniyede `danger`.
  - Puan, doğru ve yanlış sayaçları normal Nunito.
- [ ] **Step 4: Avatar ve sonuç.** Avatar ızgarası kartları `CARD`; seçili kartın kenarlığı 2 px `accent`. Sonuç kartında puan `font(56, weight="extrabold")`, üç istatistik tek satırda, "Sıradaki öğrenci" `BTN_PRIMARY`, "Ayarlar" `BTN_SECONDARY`.
- [ ] **Step 5: Liderlik tablosu.** Satırlar Görev 4'teki satır biçiminde. İlk üç sıra numarası `action` renginde.
- [ ] **Step 6:** Run tests → PASS. Kontrol noktası: bir tur oynanır (doğru ve yanlış), sonuç kartı ve liderlik tablosu görünür.

---

### Görev 8: Öğrenci seçme çekmecesi

**Files:**
- Modify: `drawer_hud.py` (`_setup_ui`, `_style_pick_button`, `refresh_display`, `toggle_collapse`, `apply_theme`)
- Modify: `tests/test_design_rules.py` (`CHECKED_FILES += ["drawer_hud.py"]`)

**Interfaces:** Kurucu, `start_pick`, `refresh_classes_dropdown`, `refresh_display`, `_dialog`, üstte tutma metotları korunur. `full_width` 344 → 380, `panel_height` 146 → 176 olur. Kapalı genişlik (`collapsed_width = 44`) aynı kalır.

- [ ] **Step 1:** `CHECKED_FILES` eklemesi → FAIL ("PANEL", "KALEM", "GERİ", "SIFIRLA", mono_font).
- [ ] **Step 2:**
  - Dış kart: `bg_main` zemin, yarıçap 14, 1 px `border`.
  - Sol tutamaç: 44 px genişlik, `bg_sidebar` zemin. Ortasında 20 px ok simgesi, Canvas ile çizilir; açıkken "›", kapalıyken "‹". Dikey harfler kalkar.
  - Üst satır: sınıf seçici (`OPTION_MENU`), "Kalan 5/6" (13 bold `text_secondary`), sağda iki 32×32 simge butonu: kalem ve ana pencere. Simgeler `screen_pen._make_icon("pen")` ile ve ev simgesi; ipucu metinleri "Kalem" ve "Ana pencere".
  - Orta: öğrenci adı 20 extrabold. Bekleme metni "Öğrenci seçmek için butona basın".
  - Alt satır: `BTN_PRIMARY` "Öğrenci seç" (tur bitince "Yeni tur başlat"), yanında `BTN_QUIET` "Geri al" ve "Sıfırla".
- [ ] **Step 3:** Run tests → PASS. Kontrol noktası: çekmece açılıp kapanır, öğrenci seçilir, tur biter ve yeni tur başlar. Beyaz tahta açıkken titreme olmadığı `zorder2` betiğiyle yeniden doğrulanır.

---

### Görev 9: Kalem çubuğu, animasyonlar ve güncelleme penceresi

**Files:**
- Modify: `screen_pen.py` (`_make_icon` renkleri, `_setup_ui`, `_build_*_popover`, `_setup_tooltip_window`, `_refresh_button_Highlights`, perde metni)
- Modify: `notebook_overlay.py` (yazı tipi çağrıları ve büyük harfli metinler)
- Modify: `auto_updater.py` (`_UpdateProgressDialog` görünümü)
- Modify: `tests/test_design_rules.py` (`CHECKED_FILES += ["screen_pen.py", "notebook_overlay.py", "auto_updater.py"]`)

**Interfaces:** `_make_icon(kind: str, size: int, color: str = None) -> tk.PhotoImage` imzası korunur; varsayılan çizgi rengi mürekkep `#1F2A37` olur. Çubuk boyutları ve konum mantığı değişmez.

- [ ] **Step 1:** `CHECKED_FILES` eklemesi → FAIL ("PERDEYİ SÜRÜKLE", "NOVABOARD", "SIRA YENİLENİYOR", `"::::"`).
- [ ] **Step 2: Kalem çubuğu.**
  - Zemin `bg_main`, yarıçap 14.
  - Tutamaç `::::` yazısı yerine Canvas ile çizilmiş 2×3 nokta ızgarası (`text_muted`).
  - Araç butonları 44×44, yarıçap 12. Seçili araç `action` zemin ve beyaz simge; diğerleri zeminsiz, hover `bg_hover`.
  - Açılır paneller ve ipucu balonu `CARD` dilinde, metinler 13 Nunito.
  - Perde metni "Perdeyi sürükle".
- [ ] **Step 3: Animasyonlar.** `notebook_overlay.py` içindeki yazı tipi aileleri `ui_kit.APP_FONT` olur. Büyük harfli metinler cümle düzenine geçer: "Novaboard", "Sıra yenileniyor". Kâğıt ve çizgi renkleri içerik rengi olarak kalır. Rozet ve vurgu renkleri Defter paletine çekilir: lacivert `#1F3A5F`, mercan `#C8461F`.
- [ ] **Step 4: Güncelleme penceresi.** `CARD` dili; başlık 15 bold, ilerleme çubuğu `accent`, "İptal" `BTN_SECONDARY`. `Segoe UI` sabit yazıları `font()` çağrısına çevrilir.
- [ ] **Step 5:** Run tests → PASS. Kontrol noktası: kalem araçlarının hepsi, tahta modları ve perde denenir; bir öğrenci seçilir ve animasyon izlenir.

---

### Görev 10: Kurallar dosyaları, temizlik ve son doğrulama

**Files:**
- Rewrite: `SYSTEM_DESIGN_RULES.md`, `.antigravity/rules.md`
- Modify: `ui_kit.py` (geçiş takma adları silinir: `mono_font`, `BTN_ACCENT`, `BTN_SUCCESS`, `BTN_INNER`, `BTN_CARD`, `CARD_INNER`, `BTN_DANGER`)
- Delete: `soundEngine.ts` (hiçbir yerde kullanılmıyor; yalnızca eski kurallar dosyası anıyordu)
- Create: `tools/ekran_goruntusu.py`
- Modify: `tests/test_design_rules.py` (`CHECKED_FILES` = depodaki tüm arayüz `.py` dosyaları; `customtkinter/`, `tests/`, `tools/`, `build_exe.py` hariç)

**Interfaces:** `tools/ekran_goruntusu.py [--olcek 1.0|1.1|1.2] [--tema defter|sakin|karatahta] --cikti KLASOR`.
- Geçici bir APPDATA ile programı açar ve örnek sınıf ekler.
- Şu pencerelerin **yalnızca kendi sınırlarını** PNG olarak kaydeder: ana pencere (3 sekme ve 4 araç alt sekmesi), çekmece, kalem çubuğu ve açık bir açılır panel, kelime oyunu (kurulum, oyun, sonuç).
- Masaüstünün tamamının görüntüsünü almaz.

- [ ] **Step 1:** `CHECKED_FILES` genişletilir → kalan ihlaller listelenir → FAIL.
- [ ] **Step 2:** İhlaller giderilir; takma adlar silinir; `soundEngine.ts` silinir.
- [ ] **Step 3:** Kurallar dosyaları yeniden yazılır. İçerik, tasarım belgesindeki şu bölümlerin kısa kural hâlidir: "Renkler", "Yazı", "Şekil ve boşluk", "Ortak bileşenler", "Kaçınılacaklar", "Dil ve metinler". Bileşen adları (`BTN_PRIMARY` vb.) ve "her ekranda tek ana buton" kuralı açıkça yazılır. `.antigravity/rules.md`, `SYSTEM_DESIGN_RULES.md`'ye yönlendiren 5 maddelik kısa bir özettir.
- [ ] **Step 4:** Run `python -m unittest discover -s tests` → tüm testler PASS.
- [ ] **Step 5:** `python tools/ekran_goruntusu.py --cikti <scratch>` her tema için ve `--olcek 1.2` ile çalıştırılır. Görüntüler okunup gözle kontrol edilir:
  - her ekranda en fazla bir mercan buton,
  - kesilen, taşan ya da üst üste binen öğe yok,
  - daktilo yazısı ya da BÜYÜK HARFLİ etiket yok.
- [ ] **Step 6:** `zorder2` titreme betiği ve kalem/kelime oyunu duman testleri yeniden çalıştırılır → önceki sonuçlarla aynı (tahta öne geçmiyor, 0 hata).
