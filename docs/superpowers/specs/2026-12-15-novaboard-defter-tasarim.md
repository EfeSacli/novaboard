# Novaboard "Defter" Yeniden Tasarımı

Tarih: 2026-12-15 · Durum: onay bekliyor

## Amaç ve neden

Novaboard; öğretmenlerin sınıfta, akıllı tahtada ve kendi bilgisayarında kullandığı bir araç. Geliştirici, programın mevcut görünümünü kullanan herkesin "yapay zekayla yapılmış" diye nitelendirdiğini söylüyor. Bu algıyı yaratanlar şunlar: temalar, butonlar, yazılar ve renkler.

Bunun kaynağı, projedeki tasarım kurallarının arayüzü bilinçli olarak bir "geliştirici terminali" gibi tarif etmesi. Bu kurallar `SYSTEM_DESIGN_RULES.md` ve `.antigravity/rules.md` dosyalarında; sonuçları:
- daktilo (monospace) yazılı sayılar ve rozetler,
- KÜÇÜK BÜYÜK HARFLİ etiketler, `::` tutamaçlar ve alt alta dizilmiş "N O V A" harfleri,
- Tailwind'in varsayılan zümrüt yeşili ve çinko grisi,
- her şeyi saran özdeş gri kutular.

Hedef: öğretmenlerin ve öğrencilerin "biri bunu özenle, okul için tasarlamış" diye hissedeceği sıcak, sade ve modern bir arayüz.

Seçilen yön: **A · Defter**. Sıcak kâğıt rengi zemin, mürekkep lacivert, mercan vurgu ve yuvarlak hatlı bir yazı tipi. Sohbette gösterilen taslak bu yönün referansıdır.

## Hedefler

- Tüm ekranlar tek ve tutarlı bir görsel dil konuşur: aynı renkler, aynı yazı ölçeği, aynı buton ve etiket biçimleri.
- Akıllı tahtada 2-3 metreden okunabilirlik: büyük, yuvarlak yazı; yeterli kontrast; geniş dokunma alanları.
- Her ekranda tek bir ana eylem (mercan renkli buton) ve onun açıkça öne çıkması.
- Görünümü belirleyen kurallar dosyalarının yeni dile göre yeniden yazılması. Böylece ileride eklenen özellikler de aynı dili konuşur.

## Hedef olmayanlar

- Programın işlevleri, veri biçimi ve akışları değişmez. Seçim, kelime oyunu, kalem ve güncelleme davranışı aynı kalır. Bu belge yalnızca görünüm ve yerleşim hakkındadır.
- Arayüz web teknolojisine taşınmaz.
- Ses tasarımı değişmez.

## Kaçınılacaklar (çalışsa bile başarısızlık sayılır)

- Daktilo yazısı (sayılarda dahil), BÜYÜK HARFLİ etiketler, köşeli parantezli rozetler (`[READY]`).
- Teknik/terminal dili: "telemetri", "latency", "CTX", `>` ile başlayan log satırları.
- Gradyan, neon, parlama, mor-mavi "yapay zeka" renkleri, ikon yerine emoji.
- Her şeyin aynı gri kutuya konduğu tekdüze yüzeyler; kutu içinde kutu.
- Bir ekranda birden fazla renkli ana buton.

## Kısıtlar

- Arayüz CustomTkinter + Tkinter Canvas üzerinde kalır. Bu yüzden gerçek gölge, bulanıklık ve geçiş efekti yoktur. Derinlik; renk tonu, ince çizgi ve boşlukla verilir.
- Windows 10/11 ve Pardus ETAP (X11, Python 3.7+) üzerinde aynı görünmelidir.
- Yazı tipi programla birlikte gelir. Yüklenemezse sistem yazısına (Windows: Segoe UI, Pardus: DejaVu Sans) düşülür ve program bozulmaz.
- Kayıtlı kullanıcı ayarları (eski tema kimlikleri dahil) hata vermeden yeni temalara eşlenmelidir.

## Yaklaşımlar

1. **Aynı altyapıda baştan giydirme (seçilen).** Yeni bir tasarım temeli kurulur: renk ve tema dosyası, ortak bileşenler ve gömülü yazı tipi. Ardından her ekranın düzeni yeniden ele alınır. Kurulum ve Pardus uyumu korunur, "yapay zeka havası"nın kaynağı olan düzen sorunları çözülür. Bedeli: gölge ve animasyon gibi web incelikleri yoktur.
2. **Web teknolojisiyle yeniden yazmak.** Taslağın birebir aynısı ve zengin efektler mümkün olurdu. Ama program neredeyse baştan yazılır, Pardus'a ek bileşen kurmak gerekir ve eski tahtalarda performans riski taşır. Elendi.
3. **Yalnızca renk ve yazı tipini değiştirmek.** En hızlısı, ama gri kutular, daktilo sayılar ve sıkışık düzen kalır. Şikâyetin kaynağı olan düzeni çözmez. Elendi.

Seçimi geliştirici bıraktı ("sen seç"). 1. yol, kurulumu bozmadan şikâyeti çözen tek yol olduğu için seçildi.

## Tasarım

### Renkler: "Defter" teması (varsayılan)

| Rol | Değer | Kullanım |
|---|---|---|
| Kâğıt (zemin) | `#FBF7EF` | Ana pencere zemini |
| Kenar çubuğu | `#F5EFE3` | Sol sınıf listesi |
| Kart | `#FFFFFF` | Liste satırları, kartlar, diyaloglar |
| Çizgi | `#EDE5D4` | 1 px kenarlıklar, ayraçlar |
| Üzerine gelince | `#F3ECDD` | Satır ve ikincil buton hover |
| Mürekkep (yazı) | `#1F2A37` | Başlıklar ve gövde yazısı |
| İkincil yazı | `#6E6452` | Açıklamalar (kâğıt üzerinde ≥ 4.5:1) |
| Silik yazı | `#8A7F6C` | Yalnızca 16 px ve üzeri ipuçları |
| Lacivert (seçim) | `#1F3A5F` / hover `#2A4A75` | Seçili sınıf, seçili sekme, odak |
| Mercan (ana eylem) | `#C8461F` / hover `#B23C19` | Ekranda tek ana buton (beyaz yazıyla 4.8:1; taslaktaki `#E4572E` 3.7:1 kaldığı için koyulaştırıldı) |
| Sırada | nokta `#2E9E6A`, etiket `#E3F4EA` / `#1D6B47` | Öğrenci durumu |
| Söz aldı | nokta `#B8AE9C`, etiket `#F1ECE2` / `#6E6452` | Öğrenci durumu |
| Muaf | nokta `#C98A1B`, etiket `#FBEFD9` / `#8A5A08` | Öğrenci durumu |
| Tehlike | yazı `#A8331F`, zemin `#FBE9E5` | Silme ve temizleme |

Yazı/zemin çiftleri en az 4.5:1 kontrastla seçildi; silik yazı (3.7:1) yalnızca büyük yazıda kullanılır. Tüm renkler tema anahtarlarıyla verilir; kod içinde sabit renk yazılmaz. Öğrenci avatarları, kalem paleti ve tahta zeminleri birer içerik rengi olduğu için bu kuralın dışındadır.

### Temalar

Sekiz tema üçe iner. Her biri özenle ayarlanmış tam bir renk setidir:

- **Defter** (varsayılan): yukarıdaki tablo.
- **Sakin**: beyaz ve açık gri zemin, tek vurgu rengi mavi `#2457D6`, mürekkep `#111827`. Taslaktaki B.
- **Kara tahta**: koyu yeşil zemin `#203A30`, tebeşir beyazı yazı `#F4F1E8`, sarı tebeşir vurgu `#F2C94C`. Taslaktaki C. Koyu tema isteyenler için.

Eski kayıtlı temalar şöyle eşlenir:
- `light`, `slate_light`, `sunset` → Defter
- `dark`, `midnight`, `ocean`, `lavender`, `chalkboard` → Kara tahta

"Özel zemin rengi" ve "özel vurgu rengi" seçicileri kaldırılır; kayıtlı değerler yok sayılır. *(Benim kararım: serbest renk seçimi okunaksız birleşimlere yol açıyor ve tutarlılığı bozuyordu. İstenirse geri eklenebilir.)*

### Yazı

- Yazı tipi: **Nunito** (OFL lisanslı, `assets/fonts/Nunito[wght].ttf`). Program açılırken CustomTkinter'ın yazı tipi yükleyicisiyle kaydedilir.
- Ölçek (px): ekran başlığı 24 kalın · bölüm başlığı 18 kalın · gövde 15 · küçük yazı 13 · en küçük 12. Akıllı tahta ölçeği ayarı bunları orantılı büyütür.
- Kalınlık: gövde normal (400), vurgular yarı kalın (700), başlıklar ekstra kalın (800).
- Sayılar (sayaç, puan, kalan öğrenci) de Nunito ile yazılır. Daktilo yazısı hiçbir yerde kullanılmaz.
- Büyük-küçük harf: her yerde cümle düzeni ("Öğrenci seç", "Seçimleri sıfırla"). Tamamı büyük harf yalnızca kelime oyunundaki İngilizce kelimede kalabilir, o da içerik olduğu için.

### Şekil ve boşluk

- Köşe yarıçapı: butonlar ve girişler 12, kartlar 14, durum etiketleri tam yuvarlak.
- Kenarlık: yalnızca 1 px "çizgi" rengi. Kutu içinde kutu yok: bir kartın içindeki öğeler kenarlıksız durur.
- Boşluk ölçeği: 4, 8, 12, 16, 24, 32. Liste satırı yüksekliği 44 (dokunmaya uygun), ana buton yüksekliği 44.
- Yüzey katmanları en fazla üç: kâğıt → kart → seçili/hover tonu.

### Ortak bileşenler (`ui_kit.py`)

- **Ana buton**: mercan zemin, beyaz yazı, kalın. Ekranda en fazla bir tane.
- **İkincil buton**: beyaz zemin, çizgi kenarlık, mürekkep yazı.
- **Sessiz buton**: zeminsiz, ikincil yazı rengi. "Sil" gibi satır içi eylemler için; üzerine gelince tehlike tonuna döner.
- **Tehlike butonu**: açık kırmızı zemin, koyu kırmızı yazı. Yalnızca onay isteyen silme işlemleri.
- **Durum etiketi**: renkli nokta + sade kelime ("Sırada", "Söz aldı", "Muaf"), yuvarlak açık zemin.
- **Sekmeler**: lacivert seçili hap, diğerleri zeminsiz yazı.
- **Kart**: beyaz, 14 yarıçap, 1 px çizgi.
- **Sayı kutusu**: büyük Nunito sayı ve altında küçük ikincil yazıyla bir etiket (örn. "6 öğrenci"). Ayrı kutular yerine tek satırda "6 öğrenci · 1'i söz aldı · 5'i sırada" biçimi tercih edilir.

### Ekranlar

1. **Ana pencere**
   - Sol kenar çubuğu: "Novaboard" adı, "Sınıflarım" başlığı, sınıf listesi (seçili sınıf lacivert hap) ve kesik çizgili "+ Sınıf ekle".
   - Yeniden adlandır ve sil eylemleri seçili sınıfın sağ tık / "⋯" menüsüne taşınır.
   - Üstte üç sekme (Sınıf listesi, Öğretmen araçları, Ayarlar) ve "Derse başla" ana butonu (çekmece moduna geçer).
2. **Sınıf listesi**
   - Başlık: sınıf adı ve tek satır özet.
   - Araç satırı: arama kutusu, "Öğrenci ekle" girişi ve ikincil "Toplu ekle". "Seçimleri sıfırla" ve "Listeyi temizle" bir "⋯" menüsüne alınır.
   - Satırlar beyaz kart: sıra numarası soluk normal yazıyla, ad kalın, sağda durum etiketi (tıklayınca durum değişir) ve sessiz "Sil".
3. **Öğretmen araçları**
   - Alt sekmeler aynı sekme bileşeniyle: Ders sayacı, Grup oluşturucu, Kelime yarışması, Ders notları.
   - **Sayaç:** dev Nunito rakamlar, altında hazır süre hapları ve tek ana buton (Başlat/Duraklat).
   - **Gruplar:** her grup ayrı bir kart, başlığında grup numarası ve renkli bir şerit.
   - **Notlar:** kâğıt dokulu (açık çizgili) yazı alanı.
4. **Kelime yarışması**
   - Kurulum tek sütun ve numaralı adımlar halinde: 1 Sınıf ve ünite, 2 Soru türü, 3 Süre. Altta "Öğrenci seç" ana butonu.
   - Avatar seçimi ve sonuç kartı aynı kart ve buton dilini kullanır.
   - Oyun ekranında İngilizce kelime çok büyük yazılır. Şıklar geniş, 2×2 beyaz kartlar: doğru cevap yeşil, yanlış cevap tehlike tonu. Süre çubuğu ince ve yuvarlak.
5. **Ayarlar**: tek sütunlu bölümler halinde (Görünüm, Ses, Kalem, Yedekleme). Her ayar bir satır: solda ad ve kısa açıklama, sağda kontrol. Tema seçimi üç küçük önizleme kartıyla yapılır.
6. **Öğrenci seçme çekmecesi**
   - Kâğıt zeminli, 14 yarıçaplı kart.
   - "N O V A" dikey yazısı yerine sol kenarda ok simgeli ince bir tutamaç.
   - Sınıf seçici, büyük öğrenci adı, "Kalan 5/6" yazısı (Nunito), mercan "Öğrenci seç" butonu, ve "Geri al" ile "Yeni tur" sessiz butonları.
   - "PANEL" ve "KALEM" yazılı butonlar yerine simgeli butonlar ve ipuçları.
7. **Kalem çubuğu**
   - Kâğıt zeminli dikey çubuk, `::` yerine nokta ızgarası tutamaç.
   - Simgeler mürekkep renginde, seçili araç mercan zeminli yuvarlak kare içinde.
   - Açılır paneller (renk, kalınlık, şekiller, tahta) aynı kart dilinde. Ekrana çıkan yazılar cümle düzeninde ("Perdeyi sürükle").
8. **Öğrenci seçme animasyonu ve tur sıfırlama animasyonu**: zaten defter/kâğıt temalı. Yalnızca yazıları Nunito'ya, renkleri yeni palete çekilir. "NOVABOARD" ve "SIRA YENİLENİYOR" gibi büyük harfli yazılar cümle düzenine geçer.
9. **Diyaloglar** (toplu ekleme, geçmiş, özel kelimeler, güncelleme ilerlemesi): kart + başlık + gövde + sağ altta "İptal" (ikincil) ve tek ana buton. Sistemin kendi `messagebox` pencereleri olduğu gibi kalır.

### Dil ve metinler

- Sade, sıcak Türkçe; resmî kalıplar kısaltılır. Örneğin "Sınıf kaydı başarıyla oluşturulmuştur." → "Sınıf eklendi."
- Teknik terimler arayüzden kalkar. Hiçbir yerde görünmeyen `log_action` / telemetri kalıntıları kaldırılır.

### Kurallar dosyaları

`SYSTEM_DESIGN_RULES.md` ve `.antigravity/rules.md` bu belgedeki dile göre yeniden yazılır:
- renk tablosu, yazı ölçeği, bileşenler,
- "Kaçınılacaklar" listesi.

Eski "monospace zorunluluğu", "AUDIO: ON durum çubuğu", "mikro log" ve "diff görüntüleyici" maddeleri çıkarılır.

## Kararlaştırılanlar

- Yön: A · Defter (geliştiricinin seçimi).
- Yaklaşım: aynı altyapıda baştan giydirme (geliştirici seçimi bana bıraktı).
- Yazı tipi: Nunito, programla birlikte paketlenir. **İndirme izni bekliyor.** Verilmezse sistem yazılarıyla ilerlenir; görünüm daha az karakterli olur ama tasarımın geri kalanı aynı kalır.

## Uygulayıcıya bırakılanlar

- Simgelerin ayrıntılı çizimi (mevcut `_make_icon` çizim kodu yeni renk ve kalınlığa uyarlanır).
- Kenar durumlarda (çok uzun sınıf ya da öğrenci adı, 40+ öğrencili liste) satır içi kısaltma biçimi.
- Ekran ekran doğrulama: her ekranın yalnızca program pencerelerinin görüntüsü alınarak (masaüstünün tamamı değil) eski ve yeni hali karşılaştırılır. Mevcut 15 otomatik test geçmeye devam etmelidir.
