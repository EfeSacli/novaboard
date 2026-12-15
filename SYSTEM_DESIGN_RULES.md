# Novaboard tasarım kuralları ("Defter")

Novaboard sınıfta, akıllı tahtada ve öğretmen masasında kullanılır. Arayüz bir öğretmenin defteri gibi sıcak, sade ve okunaklı görünmelidir; bir geliştirici aracı ya da "yapay zeka ile yapılmış" bir panel gibi değil. Yeni bir ekran ya da değişiklik bu kurallara uyar. `tests/test_design_rules.py` kuralların bir kısmını kaynak koddan otomatik denetler.

Ayrıntılı gerekçeler için: `docs/superpowers/specs/2026-12-15-novaboard-defter-tasarim.md`.

---

## 1. Renkler

Renkler yalnızca `theme_manager.py` içindeki tema anahtarlarıyla kullanılır. Ekran kodunda sabit renk (`"#..."`) yazılmaz. Öğrenci avatarları, kalem paleti, tahta zeminleri ve animasyon çizimleri içerik rengi sayılır, bu kuralın dışındadır.

| Anahtar | Defter değeri | Kullanım |
|---|---|---|
| `bg_main` | `#FBF7EF` | Kâğıt: pencere zemini |
| `bg_sidebar` | `#F5EFE3` | Sol sınıf listesi, tutamaçlar |
| `bg_card` | `#FFFFFF` | Kartlar, liste satırları, diyaloglar |
| `border` | `#EDE5D4` | 1 px kenarlık ve ayraçlar |
| `bg_hover` | `#F3ECDD` | Üzerine gelme, sakin seçili durum |
| `text_primary` | `#1F2A37` | Mürekkep: başlık ve gövde |
| `text_secondary` | `#6E6452` | Açıklamalar |
| `text_muted` | `#8A7F6C` | Yalnızca büyük ipucu yazıları |
| `accent` | `#1F3A5F` | Lacivert: seçili sınıf, seçili sekme, seçili seçenek |
| `action` | `#C8461F` | Mercan: ekrandaki tek ana eylem |
| `danger_text` / `danger_bg` | `#A8331F` / `#FBE9E5` | Silme ve temizleme |

- Yazı ile zemini arasında en az 4.5:1 kontrast olur (`theme_manager.contrast_ratio`).
- Üç tema vardır: **Defter** (varsayılan), **Sakin**, **Kara tahta**. Her tema bütün anahtarları tanımlar. Eski tema kimlikleri `LEGACY_THEME_MAP` ile eşlenir.

## 2. Yazı

- Yazı tipi programla gelen **Nunito**'dur (`assets/fonts`). Yüklenemezse Windows'ta Segoe UI, Pardus'ta DejaVu Sans kullanılır.
- Yazı her zaman `ui_kit.font(size, bold=..., weight=...)` ile verilir. Ağırlıklar: `regular`, `semibold`, `bold`, `extrabold`.
- Ölçek: ekran başlığı 24 extrabold · bölüm başlığı 18 bold · gövde 15 · küçük yazı 13 · en küçük 12.
- Sayılar (sayaç, puan, kalan öğrenci) de Nunito ile yazılır. **Daktilo (monospace) yazısı hiçbir yerde kullanılmaz.**

## 3. Şekil ve boşluk

- Köşe yarıçapı: butonlar ve girişler `RADIUS_BUTTON` (12), kartlar `RADIUS_CARD` (14), durum etiketleri tam yuvarlak.
- Kenarlık yalnızca 1 px `border` rengindedir. Kutu içinde kutu yapılmaz: kartın içindeki öğeler kenarlıksız durur.
- Boşluk ölçeği: 4, 8, 12, 16, 24, 32.
- Liste satırı ve ana buton yüksekliği 44 (`ROW_HEIGHT`, `BUTTON_HEIGHT`), dokunmaya uygun.
- Yüzey katmanı en fazla üç: kâğıt → kart → seçili/hover tonu.

## 4. Ortak bileşenler (`ui_kit.py`)

| Bileşen | Ad | Görünüm |
|---|---|---|
| Ana buton | `BTN_PRIMARY` / `button(..., kind="primary")` | Mercan zemin, beyaz kalın yazı |
| İkincil buton | `BTN_SECONDARY` / `kind="secondary"` | Beyaz zemin, 1 px çizgi, mürekkep yazı |
| Sessiz buton | `BTN_QUIET` / `kind="quiet"` | Zeminsiz, ikincil yazı; "Sil", "Sıfırla" gibi satır içi eylemler |
| Tehlike butonu | `BTN_DANGER_SOFT` | Açık kırmızı zemin; yalnızca onay isteyen silmeler |
| Seçili seçenek | `BTN_SELECTED` | Lacivert hap; sekme ve seçenek grupları |
| Kart | `CARD` | Beyaz, 14 yarıçap, 1 px çizgi |
| Durum etiketi | `status_chip(...)` | Renkli nokta + "Sırada", "Söz aldı", "Muaf" |
| Menü butonu | `menu_button(...)` | Seyrek kullanılan işlemleri tek menüde toplar |

- **Her ekranda en fazla bir ana (mercan) buton vardır.** Diğer eylemler ikincil ya da sessizdir.
- Tema değişince yeniden boyanması gereken her bileşen `self.styled(widget, STİL)` ile kaydedilir.
- Uzun adlar `ellipsize(text, n)` ile kısaltılır; yazı taşmaz, kesilmez, üst üste binmez.

## 5. Kaçınılacaklar

Çalışsa bile başarısızlık sayılır:

- Daktilo yazısı, BÜYÜK HARFLİ etiketler, köşeli parantezli rozetler (`[READY]`), `::::` gibi karakterden tutamaçlar.
- Teknik ya da terminal dili: "telemetri", "latency", "CTX", `>` ile başlayan log satırları, diff görünümleri.
- Gradyan, neon, parlama, mor-mavi "yapay zeka" renkleri, simge yerine emoji yığını.
- Her şeyin aynı gri kutuya konduğu tekdüze yüzeyler; kutu içinde kutu.
- Bir ekranda birden fazla renkli ana buton.
- Dikey yazılmış harfler ("N O V A") ya da yalnızca harften oluşan düğmeler ("PANEL", "KALEM"); bunların yerine simge ve ipucu kullanılır.

## 6. Dil ve metinler

- Her yerde cümle düzeni: "Öğrenci seç", "Seçimleri sıfırla", "Perdeyi sürükle".
- Sade, sıcak Türkçe; resmî kalıplar kısaltılır. "Sınıf kaydı başarıyla oluşturulmuştur." yerine "Sınıf eklendi."
- Uyarılar ne olduğunu ve ne yapılacağını söyler: "Önce ana pencereden bir sınıf ekleyin."
- Kayıtlı ayar değerleri ("Şeffaf Ekran", "Çok Kalın") değiştirilmez; ekranda cümle düzeninde gösterilir.

## 7. Ses

- Sesler programın içinde kısa ve yumuşak olarak üretilir (`sound_effects.py`); hazır ses dosyası kullanılmaz.
- Seçim tıkırtısı kısa ve alçak, onay sesi tok, hata sesi alçak frekanslıdır; alarm ya da tiz bip yoktur.
- Ses, Ayarlar sekmesinden açılıp kapatılır.

## 8. Platform

- Arayüz CustomTkinter ve Tkinter Canvas ile yazılır; gerçek gölge ve bulanıklık yoktur. Derinlik renk tonu, ince çizgi ve boşlukla verilir.
- Windows 10/11 ve Pardus ETAP (X11, Python 3.7+) aynı görünmelidir. Simgeler PIL gerektirmeden çizilir.
- Akıllı tahta ölçeği (1.0 / 1.1 / 1.2) bütün ekranları orantılı büyütür; 1366x768 ekranda hiçbir şey kesilmez.
- Ekran görüntüsüyle kontrol için: `python tools/ekran_goruntusu.py --cikti KLASOR [--tema ...] [--olcek ...]`.
