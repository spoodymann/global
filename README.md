# Spoodyman Global

Yabancı at yarışı raporlarının yayınlandığı statik site: <https://spoodymann.github.io/global/>

## Yapı

- `index.html` — ana sayfa
- `raporlar.html` — ülkeye göre filtrelenebilen tüm rapor listesi
- `hakkinda.html` — kaynaklar ve rapor okuma kılavuzu
- `rapor/` — kilitli biçimde üretilmiş rapor HTML'leri (olduğu gibi kopyalanır, düzenlenmez)
- `css/style.css` — mevcut Spoodyman sitesinin stili + global ek stilleri
- `site_uret.py` — raporları kaynak klasörden kopyalar, liste/ana sayfaları ve sitemap'ı yeniden üretir
- `guncelle.ps1` — üretim + commit + push

## Güncelleme

Raporlar `C:\Users\Monster\OneDrive\Desktop\yabancı` klasörüne üretildiğinde:

```powershell
powershell -ExecutionPolicy Bypass -File .\guncelle.ps1
```

Betik yalnızca **en yeni iki takvim gününün** raporlarını yayında tutar; eskilerini `rapor/` klasöründen siler (kalıcı hafıza maddesi 22). Commit kimliği `spoodymann <spoodymann@gmail.com>` kullanılır.

## GitHub Pages

Repo: `spoodymann/global`, Pages kaynağı `main` dalının kökü. Yeni commit sonrası yayın birkaç dakika içinde güncellenir.
