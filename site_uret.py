"""Spoodyman Global — raporları kopyalar, ana sayfa ve rapor listesini üretir.

Kullanım: python site_uret.py
Kaynak: C:\\Users\\Monster\\OneDrive\\Desktop\\yabancı
Kural: yalnızca en yeni iki takvim gününün raporları yayında tutulur (hafıza maddesi 22).
"""

from __future__ import annotations

import html
import re
import shutil
from datetime import date, datetime, timedelta
from pathlib import Path

KOK = Path(__file__).resolve().parent
KAYNAK = Path(r"C:\Users\Monster\OneDrive\Desktop\yabancı")
RAPOR = KOK / "rapor"
BASE = "https://spoodymann.github.io/global/"
ANA_SITE = "https://spoodymann.github.io/spoodymann/"

# Basit erişim kilidi: şifre düz metin tutulmaz, tuzlu SHA-256 özeti JS'te durur.
# Çerez yalnızca /global/ yolunda geçerlidir; Türkiye sitesini etkilemez.
SIFRE_TUZU = "spoodyman-global-2026"
SIFRE_OZETI = "6fe2b7e9b97b78674567d9f3f2bd0b3c0a7035515feffd36903261b03e6b5fcf"
GATE_COOKIE = "spoody_global"

_GATE = """
<style data-sp-gate>
html.sp-locked body > *:not(#sp-gate){display:none!important}
#sp-gate{position:fixed;inset:0;z-index:2147483647;background:#08131f;display:flex;align-items:center;justify-content:center;padding:20px;color:#e9f1f7;font-family:"Segoe UI",Roboto,Arial,sans-serif}
.sp-kart{background:#0e1f31;border:1px solid #1d3348;border-radius:14px;max-width:380px;width:100%;padding:28px;box-shadow:0 20px 60px rgba(0,0,0,.55)}
.sp-kart h1{margin:0 0 6px;font-size:18px;letter-spacing:1.2px}
.sp-kart h1 span{color:#19d3c5}
.sp-kart p{color:#8fa8bd;font-size:13px;margin:0 0 16px}
.sp-kart input{width:100%;box-sizing:border-box;padding:11px 12px;border-radius:8px;border:1px solid #1d3348;background:#122a41;color:#fff;font-size:14px}
.sp-kart button{margin-top:10px;width:100%;padding:11px;border:0;border-radius:8px;background:#19d3c5;color:#08131f;font-weight:700;cursor:pointer;font-size:14px}
#sp-hata{color:#ff5f6d;height:16px;margin:10px 0 0!important;font-size:12px!important}
</style>
<script>
(function(){
  var TUZ='__TUZ__', OZET='__OZET__', COOKIE='__COOKIE__';
  var PATH = location.pathname.indexOf('/global/') === 0 ? '/global/' : '/';
  function ozet(s){
    return crypto.subtle.digest('SHA-256', new TextEncoder().encode(TUZ + s))
      .then(function(b){
        return Array.prototype.map.call(new Uint8Array(b), function(x){
          return ('0' + x.toString(16)).slice(-2);
        }).join('');
      });
  }
  function girisli(){
    return document.cookie.split('; ').some(function(c){ return c === COOKIE + '=' + OZET; });
  }
  function ga(){
    if(window.__sp_ga) return;
    window.__sp_ga = 1;
    window.dataLayer = window.dataLayer || [];
    function gtag(){ dataLayer.push(arguments); }
    window.gtag = gtag;
    gtag('js', new Date());
    gtag('config', 'G-N0CWBQ8K4X');
    var s = document.createElement('script');
    s.async = 1;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=G-N0CWBQ8K4X';
    document.head.appendChild(s);
  }
  function ac(){
    document.documentElement.classList.remove('sp-locked');
    var g = document.getElementById('sp-gate');
    if(g) g.remove();
    ga();
  }
  if(girisli()){ ac(); return; }
  document.documentElement.classList.add('sp-locked');
  document.addEventListener('DOMContentLoaded', function(){
    if(document.getElementById('sp-gate')) return;
    var d = document.createElement('div');
    d.id = 'sp-gate';
    d.innerHTML = '<div class="sp-kart"><h1>SPOODYMAN <span>GLOBAL</span></h1>' +
      '<p>Raporları görüntülemek için şifre girin.</p>' +
      '<form id="sp-form"><input id="sp-sifre" type="password" autocomplete="current-password" placeholder="Şifre" required>' +
      '<button type="submit">Giriş</button></form><p id="sp-hata"></p></div>';
    document.body.appendChild(d);
    document.getElementById('sp-form').addEventListener('submit', function(e){
      e.preventDefault();
      ozet(document.getElementById('sp-sifre').value).then(function(h){
        if(h === OZET){
          document.cookie = COOKIE + '=' + OZET + '; path=' + PATH + '; max-age=315360000; SameSite=Lax; Secure';
          ac();
        } else {
          document.getElementById('sp-hata').textContent = 'Şifre hatalı.';
        }
      });
    });
  });
})();
</script>
"""
GATE_HEAD = (_GATE.replace("__TUZ__", SIFRE_TUZU)
                   .replace("__OZET__", SIFRE_OZETI)
                   .replace("__COOKIE__", GATE_COOKIE))

AYLAR = {
    1: "Ocak", 2: "Şubat", 3: "Mart", 4: "Nisan", 5: "Mayıs", 6: "Haziran",
    7: "Temmuz", 8: "Ağustos", 9: "Eylül", 10: "Ekim", 11: "Kasım", 12: "Aralık",
}

# slug öneki -> (ülke, pist adı, sıralama, rapor türü)
PISTLER = [
    ("chelmsford", "İNGİLTERE", "Chelmsford City", 0, "uk"),
    ("southwell", "İNGİLTERE", "Southwell", 0, "uk"),
    ("belmont-park", "ABD", "Belmont Park", 1, "abd"),
    ("charles-town", "ABD", "Charles Town", 1, "abd"),
    ("del-mar", "ABD", "Del Mar", 1, "abd"),
    ("gulfstream", "ABD", "Gulfstream Park", 1, "abd"),
    ("laurel-park", "ABD", "Laurel Park", 1, "abd"),
    ("turf-paradise", "ABD", "Turf Paradise", 1, "abd"),
    ("woodbine", "KANADA", "Woodbine", 2, "abd"),
    ("pornichet", "FRANSA", "Pornichet", 3, "fr"),
]

ACIKLAMA = {
    "uk": "Geegeez özeti, ATR Expert View ve 1-2-3, ATR pacechart wire adayı, Oddschecker oranları ve OLBG at yorumları.",
    "abd": "Enstantane kart: M/L ve canlı oranlar, E hız figürleri, Beyer son 3, DRF seçim/yorum, sınıf ve claim/purse hareketi.",
    "fr": "Canalturf / ZEturf / Equidia yorumları, banko ve Oddschecker oran tablosu.",
}

ULKE_SIRASI = {"İNGİLTERE": 0, "ABD": 1, "KANADA": 2, "FRANSA": 3}


def pist_bilgisi(slug: str):
    for onek, ulke, pist, sira, tur in PISTLER:
        if slug.startswith(onek):
            return ulke, pist, sira, tur
    return "DİĞER", slug.replace("-", " ").title(), 9, "diger"


def raporlari_topla() -> list[dict]:
    dosyalar = []
    for f in KAYNAK.glob("20??-??-??_*.html"):
        m = re.match(r"^(\d{4})-(\d{2})-(\d{2})_([^.]+)\.html$", f.name)
        if not m:
            continue
        tarih = date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        slug = m.group(4)
        aralik = re.search(r"_(\d+-\d+)(?:_yorum)?$", slug)
        ulke, pist, sira, tur = pist_bilgisi(slug)
        dosyalar.append({
            "dosya": f,
            "tarih": tarih,
            "ulke": ulke,
            "pist": pist,
            "sira": sira,
            "tur": tur,
            "aralik": aralik.group(1) if aralik else "",
            "yorum": slug.endswith("_yorum"),
        })

    if not dosyalar:
        return []
    en_yeni = max(d["tarih"] for d in dosyalar)
    eski_sinir = en_yeni - timedelta(days=1)
    secili = [d for d in dosyalar if d["tarih"] >= eski_sinir]
    secili.sort(key=lambda d: (-d["tarih"].toordinal(), d["sira"], d["pist"], d["dosya"].name))
    return secili


def tarih_tr(d: date) -> str:
    return f"{d.day} {AYLAR[d.month]} {d.year}"


def kart(r: dict) -> str:
    baslik = f"{r['pist']} {tarih_tr(r['tarih'])}"
    if r["aralik"]:
        baslik += f" · {r['aralik']}. Koşular"
    if r["yorum"]:
        baslik += " · Yorum"
    return (
        f'<article class="card" data-ulke="{html.escape(r["ulke"])}">\n'
        f'  <div class="meta"><span class="tag">{html.escape(r["ulke"])}</span><span>{tarih_tr(r["tarih"])}</span></div>\n'
        f'  <h3><a href="rapor/{html.escape(r["dosya"].name)}">{html.escape(baslik)}</a></h3>\n'
        f'  <p class="desc">{html.escape(ACIKLAMA.get(r["tur"], "Güncel yarış raporu."))}</p>\n'
        f'</article>\n'
    )


def sayfa(baslik: str, aciklama: str, govde: str, aktif: str, script: str = "") -> str:
    def menu(href: str, ad: str, key: str) -> str:
        aktif_sinif = ' class="active"' if key == aktif else ""
        return f'<li><a href="{href}"{aktif_sinif}>{ad}</a></li>'

    return f'''<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(baslik)}</title>
  <meta name="description" content="{html.escape(aciklama)}">
  <link rel="stylesheet" href="css/style.css">
{GATE_HEAD}</head>
<body>
  <header class="site-header">
    <div class="container nav">
      <a href="index.html" class="logo">SPOODY<span>MAN</span> <small class="logo-alt">GLOBAL</small></a>
      <nav>
        <ul class="nav-links">
          {menu("index.html", "Ana Sayfa", "ana")}
          {menu("raporlar.html", "Raporlar", "raporlar")}
          {menu("hakkinda.html", "Hakkında", "hakkinda")}
          <li><a href="{ANA_SITE}" target="_blank" rel="noopener">Türkiye Raporları ↗</a></li>
        </ul>
      </nav>
    </div>
  </header>

{govde}

  <footer class="site-footer">
    <div class="container">
      <p>&copy; 2026 Spoodyman Global. Tüm hakları saklıdır. İçerikler bilgilendirme amaçlıdır, bahis önerisi içermez. İletişim: <a href="mailto:spoodymann@gmail.com">spoodymann@gmail.com</a></p>
    </div>
  </footer>
{script}</body>
</html>
'''


def ana_sayfa(raporlar: list[dict]) -> str:
    kartlar = "".join(kart(r) for r in raporlar[:8])
    ulke_sayisi = len({r["ulke"] for r in raporlar})
    if len(raporlar) >= 2:
        gun = f"{tarih_tr(min(r['tarih'] for r in raporlar))} – {tarih_tr(max(r['tarih'] for r in raporlar))}"
    elif raporlar:
        gun = tarih_tr(raporlar[0]["tarih"])
    else:
        gun = "—"
    govde = f'''  <section class="hero">
    <div class="container">
      <h1>Yabancı At Yarışı Raporları &amp; <span>Analizler</span></h1>
      <p>İngiltere, ABD, Kanada ve Fransa koşuları için güncel form, tempo, hız figürü ve oran analizleri. Ücretsiz, sade ve her gün yenilenir.</p>
      <div>
        <a href="raporlar.html" class="btn">Raporları Görüntüle</a>
        <a href="hakkinda.html" class="btn btn-outline" style="margin-left: 10px;">Raporları Nasıl Okuruz?</a>
      </div>
    </div>
  </section>

  <main class="container">
    <section class="section">
      <div class="stats-grid">
        <div class="stat-card"><div class="value">{len(raporlar)}</div><div class="label">Yayındaki Rapor</div></div>
        <div class="stat-card"><div class="value">{ulke_sayisi}</div><div class="label">Ülke</div></div>
        <div class="stat-card"><div class="value">{html.escape(gun)}</div><div class="label">Yayın Aralığı</div></div>
        <div class="stat-card"><div class="value">0₺</div><div class="label">Abonelik Gerekmez</div></div>
      </div>
    </section>

    <section class="section">
      <h2 class="section-title">Son Raporlar</h2>
      <div class="cards-grid">
{kartlar}
      </div>
      <p style="margin-top: 20px;"><a href="raporlar.html">Tüm raporları gör &rarr;</a></p>
    </section>

    <section class="section">
      <h2 class="section-title">Rapor Türleri</h2>
      <ul>
        <li><strong>İngiltere:</strong> Geegeez özeti, ATR Expert View / 1-2-3, ATR pacechart ile wire adayı, OLBG at bazlı yorumlar.</li>
        <li><strong>ABD &amp; Kanada:</strong> Enstantane kart, E hız figürleri, DRF Beyer / analist seçimleri, sınıf ve claim/purse hareketi.</li>
        <li><strong>Fransa:</strong> Canalturf, ZEturf ve Equidia yorumları, banko ve gerçek popüler bahis oranları.</li>
      </ul>
    </section>
  </main>
'''
    return sayfa("Spoodyman Global | Yabancı At Yarışı Raporları",
                 "İngiltere, ABD, Kanada ve Fransa at yarışı raporları, hız figürleri ve analizler.",
                 govde, "ana")


def rapor_sayfasi(raporlar: list[dict]) -> str:
    kartlar = "".join(kart(r) for r in raporlar)
    script = '''
<script>
  const buttons = document.querySelectorAll('.filter-bar button');
  const cards = document.querySelectorAll('.cards-grid .card');
  buttons.forEach(function (b) {
    b.addEventListener('click', function () {
      buttons.forEach(function (x) { x.classList.remove('active'); });
      b.classList.add('active');
      const ulke = b.dataset.ulke;
      cards.forEach(function (c) {
        c.style.display = (ulke === 'TUMU' || c.dataset.ulke === ulke) ? '' : 'none';
      });
    });
  });
</script>
'''
    govde = f'''  <main class="container section">
    <h1 class="section-title" style="font-size: 1.8rem;">Tüm Raporlar</h1>
    <p style="color: var(--text-dim); margin-bottom: 18px;">En güncel yabancı yarış raporları, en yeniden eskiye sıralanır. Yalnızca son iki günün raporları yayında tutulur.</p>
    <div class="filter-bar">
      <button class="active" data-ulke="TUMU">Tümü ({len(raporlar)})</button>
      <button data-ulke="İNGİLTERE">İngiltere</button>
      <button data-ulke="ABD">ABD</button>
      <button data-ulke="KANADA">Kanada</button>
      <button data-ulke="FRANSA">Fransa</button>
    </div>
    <div class="cards-grid">
{kartlar}
    </div>
  </main>
'''
    return sayfa("Raporlar | Spoodyman Global",
                 "Yabancı at yarışı raporlarının tamamı: İngiltere, ABD, Kanada ve Fransa.",
                 govde, "raporlar", script)


def hakkinda_sayfasi() -> str:
    govde = '''  <main class="container section">
    <h1 class="section-title" style="font-size: 1.8rem;">Hakkında</h1>
    <div class="report-body">
      <p>
        Spoodyman Global, yurt dışındaki at yarışlarını Türkçe takip etmek isteyenler için hazırlanmış
        bağımsız bir rapor arşividir. Türkiye raporları <a href="https://spoodymann.github.io/spoodymann/" target="_blank" rel="noopener">Spoodyman</a> sitesinde yayınlanır.
      </p>
      <h2>Kaynaklar</h2>
      <ul>
        <li><strong>İngiltere:</strong> Geegeez, At The Races (Expert View, 1-2-3 ve pacechart), OLBG, Oddschecker.</li>
        <li><strong>ABD &amp; Kanada:</strong> Equibase Entries Plus, DRF (Beyer, Analysis &amp; Picks, Key Race, Positive ROI), TJK programı, Oddschecker.</li>
        <li><strong>Fransa:</strong> Canalturf, ZEturf, Equidia, ParisTurf ve Oddschecker.</li>
      </ul>
      <h2>Raporları Nasıl Okumalı?</h2>
      <p>
        Her rapor kendi biçiminde kilitlidir. İngiltere raporlarında <strong>wire adayı</strong> At The Races
        pacechart beklenen konumundan (1-10) türetilir; analist yorumu yalnızca ikincil teyittir.
        ABD enstantane raporlarında satır sırası sabah hattına (M/L) göredir; canlı oran yalnızca Oran sütununda görünür.
        Kırmızı satırlar Oddschecker “Most Popular Bets” verisidir; tahminci oyları ayrı ve mavi gösterilir.
      </p>
      <h2>İçerik Politikamız</h2>
      <ul>
        <li>Raporlar tamamen ücretsizdir; abonelik ya da ödeme talep etmeyiz.</li>
        <li>Yayınlanan içerikler bilgilendirme amaçlıdır, bahis önerisi içermez.</li>
        <li>Yalnızca son iki günün raporları yayında kalır; eski raporlar arşivlenmez.</li>
      </ul>
    </div>
  </main>
'''
    return sayfa("Hakkında | Spoodyman Global",
                 "Spoodyman Global hakkında ve yabancı yarış raporlarının okunması.",
                 govde, "hakkinda")


def sitemap(raporlar: list[dict]) -> str:
    # Rapor içerikleri arama motorlarınca indexlenmesin: sitemap'te yalnızca site sayfaları.
    yollar = ["", "raporlar.html", "hakkinda.html"]
    satirlar = "\n".join(
        f"  <url><loc>{BASE}{html.escape(p)}</loc></url>" for p in yollar
    )
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{satirlar}
</urlset>
'''


def kilitle(icerik: str) -> str:
    """Rapor HTML'sine giriş kilidi ve noindex ekler (kaynak dosyayı değiştirmez)."""
    parcalar = []
    if '<meta name="robots"' not in icerik:
        parcalar.append('<meta name="robots" content="noindex, nofollow, noarchive">')
    if "data-sp-gate" not in icerik:
        parcalar.append(GATE_HEAD)
    if not parcalar:
        return icerik
    ek = "\n" + "\n".join(parcalar)
    #charset her zaman en önce kalsın; ekler ondan sonra gelir.
    m = re.search(r"""<meta\s+charset=["']?utf-8["']?\s*/?>""", icerik, re.IGNORECASE)
    if not m:
        m = re.search(r"(<head[^>]*>)", icerik, re.IGNORECASE)
    if not m:
        return ek + icerik
    return icerik[:m.end()] + ek + icerik[m.end():]


def main() -> None:
    raporlar = raporlari_topla()
    RAPOR.mkdir(parents=True, exist_ok=True)
    (KOK / "css").mkdir(parents=True, exist_ok=True)

    kaynak_css = Path(r"C:\Users\Monster\OneDrive\Belgeler\GitHub\spoodyman\css\style.css")
    if kaynak_css.exists():
        shutil.copyfile(kaynak_css, KOK / "css" / "style.css")
    css_yolu = KOK / "css" / "style.css"
    ek = """
/* ===== Spoodyman Global ek stilleri ===== */
.logo-alt{font-size:.62rem;letter-spacing:1.5px;color:var(--text-dim);vertical-align:middle;margin-left:4px}
.filter-bar{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:24px}
.filter-bar button{background:var(--card);border:1px solid var(--border);color:var(--text-dim);padding:7px 15px;border-radius:999px;cursor:pointer;font-size:.85rem;font-weight:600}
.filter-bar button:hover,.filter-bar button.active{background:var(--accent);border-color:var(--accent);color:#0f1419}
"""
    icerik = css_yolu.read_text(encoding="utf-8")
    if "/* ===== Spoodyman Global ek stilleri ===== */" not in icerik:
        with open(css_yolu, "a", encoding="utf-8") as f:
            f.write("\n" + ek)

    # Kalıcı kural (AGENTS.md madde 33): yeni gün yayınlandığında eskileri sil.
    # Tutulan küme yalnızca en yeni iki takvim günüdür; sitemap ve kartlar da
    # aynı kümeden üretildiği için silinen rapor siteye geri dönmez.
    tutulan = {r["dosya"].name for r in raporlar}
    silinen = []
    for eski in sorted(RAPOR.glob("*.html")):
        if eski.name not in tutulan:
            eski.unlink()
            silinen.append(eski.name)
    if silinen:
        print("SITE TEMIZLIK: " + ", ".join(silinen))
    for r in raporlar:
        kaynak_html = r["dosya"].read_text(encoding="utf-8", errors="replace")
        (RAPOR / r["dosya"].name).write_text(kilitle(kaynak_html), encoding="utf-8")

    (KOK / "index.html").write_text(ana_sayfa(raporlar), encoding="utf-8")
    (KOK / "raporlar.html").write_text(rapor_sayfasi(raporlar), encoding="utf-8")
    (KOK / "hakkinda.html").write_text(hakkinda_sayfasi(), encoding="utf-8")
    (KOK / "sitemap.xml").write_text(sitemap(raporlar), encoding="utf-8")
    (KOK / "robots.txt").write_text(
        "User-agent: *\nDisallow: /rapor/\nSitemap: https://spoodymann.github.io/global/sitemap.xml\n",
        encoding="utf-8",
    )
    print(f"OK: {len(raporlar)} rapor, {len({r['ulke'] for r in raporlar})} ülke")


if __name__ == "__main__":
    main()
