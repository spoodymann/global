# Spoodyman Global

Yabancı at yarışı raporlarının yayınlandığı statik site: <https://spoodymann.github.io/global/>

## Yapı

- `index.html` — ana sayfa
- `raporlar.html` — ülkeye göre filtrelenebilen tüm rapor listesi
- `hakkinda.html` — kaynaklar ve rapor okuma kılavuzu
- `rapor/` — kilitli biçimde üretilmiş rapor HTML'leri (olduğu gibi kopyalanır, düzenlenmez)
- `css/style.css` — mevcut Spoodyman sitesinin stili + global ek stilleri
- `site_uret.py` — raporları kaynak klasörden kopyalar, liste/ana sayfaları ve sitemap'ı yeniden üretir
- `site_yayinla.py` — otomatik yayın motoru: üret + commit + push (kilitli, aynı anda gelen raporları tek turda toplar)
- `guncelle.ps1` — elle çalıştırma seçeneği (otomatik mekanizma bozulursa kullanılır)

## Erişim kilidi

Tüm sayfalarda basit bir şifre ekranı vardır. Şifre düz metin olarak saklanmaz; `site_uret.py` içindeki tuzlu SHA-256 özetiyle doğrulanır. Doğru girişte yalnızca `/global/` yolunda süresiz bir çerez (`spoody_global`) yazılır; aynı tarayıcıda bir daha sorulmaz. Google Analytics kodu yalnızca giriş yapıldıktan sonra yüklenir, böylece giriş yapmayan ziyaretçiler/botlar ölçüme girmez. Bu koruma sunucu tarafı kimlik doğrulama değildir; meraklı ziyaretçiyi ve botları caydırmaya yöneliktir. Rapor sayfalarına ayrıca `noindex, nofollow, noarchive` eklenir, `robots.txt` ile `/rapor/` yolu kapatılır ve rapor URL'leri `sitemap.xml`'e konmaz; ana sayfa, rapor listesi ve hakkında sayfası aranabilir kalır. Bu ayarlar yalnızca global sitesini etkiler.

## Güncelleme — tamamen otomatik

Kaynak klasördeki **her rapor üreticisi** (`rapor_uret.py`, `oran_raporu_uret.py`,
`fransa_yorum_uret.py`, `guney_afrika_uret.py`, `avustralya_uret.py`,
`enstantane_uret.py`, `enstantane_guncelle.py`, `enstantane_gunluk.py`,
`enstantane_oto.py`) raporu yazdıktan sonra `rapor_temizle.temizle_sessiz()` çağırır.
Bu nokta ayrıca `site_yayinla.py`'yi arka planda tetikler; kullanıcıya hiçbir soru sorulmaz.

- Yeni rapor veya mevcut raporun güncellenmesi → site yeniden üretilir, değişiklik varsa commit + push.
- Aynı anda birden fazla rapor üretilirse kilit dosyası tek yayın turu sağlar; sırada bekleyenler bir kez daha işlenir.
- Değişiklik yoksa commit/push yapılmaz (`Degisiklik yok` log satırı).
- Hata üretimi bozmaz; tüm durumlar `_yayin_log.txt` içine yazılır (Git tarafından izlenmez).
- Yeni Görev Zamanlayıcı görevi kurulmaz (kalıcı hafıza maddesi 31); mevcut enstantane görevleri aynı yolu kullanır.

Elle tetikleme gerekirse:

```powershell
python .\site_yayinla.py            # üret + commit + push
python .\site_yayinla.py --dene     # push yapmadan dene
powershell -ExecutionPolicy Bypass -File .\guncelle.ps1   # eski yöntem
```

Betik yalnızca **en yeni iki takvim gününün** raporlarını yayında tutar; bir sonraki günün raporları yayınlandığında geride kalanları `rapor/` klasöründen **otomatik ve kalıcı olarak siler**, kart listesi ve `sitemap.xml` de aynı kümeden yeniden üretilir (kalıcı hafıza maddeleri 22 ve 33). Silinen adlar `_yayin_log.txt` içinde `SITE TEMIZLIK:` satırıyla görünür. Commit kimliği `spoodymann <spoodymann@gmail.com>` kullanılır.

## GitHub Pages

Repo: `spoodymann/global`, Pages kaynağı `main` dalının kökü. Yeni commit sonrası yayın birkaç dakika içinde güncellenir.
