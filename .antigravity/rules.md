# Antigravity çalışma alanı kuralları (Novaboard "Defter" tasarımı)

1. **Her zaman depo kökündeki `SYSTEM_DESIGN_RULES.md` dosyasına uy.** Çelişki olursa o dosya geçerlidir.
2. **Renkler:** yalnızca `theme_manager.py` tema anahtarlarıyla (kâğıt `bg_main`, kart `bg_card`, mürekkep `text_primary`, lacivert `accent`, mercan `action`); ekran kodunda sabit `"#..."` renk yazma. Gradyan, neon, parlama ve emoji yığını yok.
3. **Yazı:** her yerde `ui_kit.font()` ile Nunito; sayılar dahil daktilo (monospace) yazısı kullanma; bütün metinler cümle düzeninde, BÜYÜK HARFLİ etiket yok.
4. **Bileşenler:** `ui_kit` içindeki `button()`, `BTN_PRIMARY`, `BTN_SECONDARY`, `BTN_QUIET`, `BTN_SELECTED`, `CARD`, `status_chip()`; her ekranda en fazla bir mercan ana buton; yarıçap 12/14, 1 px çizgi, kutu içinde kutu yok.
5. **Dil:** sade, sıcak Türkçe; telemetri, latency, `>` log satırı, diff görünümü gibi teknik öğeler arayüze girmez. Değişiklikten sonra `python -m unittest discover -s tests` çalıştır.
