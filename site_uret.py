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
#sp-gate{position:fixed;inset:0;z-index:2147483647;background:var(--color-ink);display:flex;align-items:center;justify-content:center;padding:20px;color:var(--color-paper);font-family:var(--font-body)}
.sp-kart{background:var(--color-sheet);border-top:var(--rule-bar) solid var(--color-accent);max-width:420px;width:100%;padding:var(--space-xl);color:var(--color-ink)}
.sp-kart h1{margin:0 0 var(--space-xs);font-family:var(--font-display);font-size:var(--text-2xl);font-weight:600;letter-spacing:-0.02em;line-height:1}
.sp-kart h1 span{color:var(--color-muted)}
.sp-kart p{color:var(--color-muted);font-size:var(--text-sm);margin:0 0 var(--space-md)}
.sp-kart input{width:100%;box-sizing:border-box;min-height:48px;padding:0 var(--space-md);border:var(--rule-hair) solid var(--color-muted);border-radius:0;background:var(--color-paper);color:var(--color-ink);font:400 var(--text-md)/1.4 var(--font-body)}
.sp-kart button{margin-top:var(--space-sm);width:100%;min-height:48px;border:var(--rule-hair) solid var(--color-accent);border-radius:2px;background:var(--color-accent);color:var(--color-accent-ink);font:500 var(--text-md)/1 var(--font-display);cursor:pointer}
.sp-kart button:hover{background:var(--color-accent-2)}
#sp-hata{color:var(--color-error);height:16px;margin:var(--space-xs) 0 0!important;font-size:var(--text-sm)!important}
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
    ("degisen-antrenor-jokey-tercihi", "TÜRKİYE", "Değişen Antrenör ve Jokey Tercihi", -1, "sinyal"),
    ("adana-spoody", "TÜRKİYE", "Adana Spoody Figürü", -1, "spoody"),
    ("ankara-spoody", "TÜRKİYE", "Ankara Spoody Figürü", -1, "spoody"),
    ("antalya-spoody", "TÜRKİYE", "Antalya Spoody Figürü", -1, "spoody"),
    ("bursa-spoody", "TÜRKİYE", "Bursa Spoody Figürü", -1, "spoody"),
    ("diyarbakir-spoody", "TÜRKİYE", "Diyarbakır Spoody Figürü", -1, "spoody"),
    ("elazig-spoody", "TÜRKİYE", "Elazığ Spoody Figürü", -1, "spoody"),
    ("istanbul-spoody", "TÜRKİYE", "İstanbul Spoody Figürü", -1, "spoody"),
    ("izmir-spoody", "TÜRKİYE", "İzmir Spoody Figürü", -1, "spoody"),
    ("kocaeli-spoody", "TÜRKİYE", "Kocaeli Spoody Figürü", -1, "spoody"),
    ("sanliurfa-spoody", "TÜRKİYE", "Şanlıurfa Spoody Figürü", -1, "spoody"),
    ("kilit-yaris", "TÜRKİYE", "Kilit Yarış Atları", -1, "kilit"),
    ("adana-istatistik-galop", "TÜRKİYE", "Adana İstatistik ve Galop", -1, "istat"),
    ("ankara-istatistik-galop", "TÜRKİYE", "Ankara İstatistik ve Galop", -1, "istat"),
    ("antalya-istatistik-galop", "TÜRKİYE", "Antalya İstatistik ve Galop", -1, "istat"),
    ("bursa-istatistik-galop", "TÜRKİYE", "Bursa İstatistik ve Galop", -1, "istat"),
    ("diyarbakir-istatistik-galop", "TÜRKİYE", "Diyarbakır İstatistik ve Galop", -1, "istat"),
    ("elazig-istatistik-galop", "TÜRKİYE", "Elazığ İstatistik ve Galop", -1, "istat"),
    ("istanbul-istatistik-galop", "TÜRKİYE", "İstanbul İstatistik ve Galop", -1, "istat"),
    ("izmir-istatistik-galop", "TÜRKİYE", "İzmir İstatistik ve Galop", -1, "istat"),
    ("kocaeli-istatistik-galop", "TÜRKİYE", "Kocaeli İstatistik ve Galop", -1, "istat"),
    ("sanliurfa-istatistik-galop", "TÜRKİYE", "Şanlıurfa İstatistik ve Galop", -1, "istat"),
    ("adana-tempo", "TÜRKİYE", "Adana Tempo", -1, "tempo"),
    ("ankara-tempo", "TÜRKİYE", "Ankara Tempo", -1, "tempo"),
    ("antalya-tempo", "TÜRKİYE", "Antalya Tempo", -1, "tempo"),
    ("bursa-tempo", "TÜRKİYE", "Bursa Tempo", -1, "tempo"),
    ("diyarbakir-tempo", "TÜRKİYE", "Diyarbakır Tempo", -1, "tempo"),
    ("elazig-tempo", "TÜRKİYE", "Elazığ Tempo", -1, "tempo"),
    ("istanbul-tempo", "TÜRKİYE", "İstanbul Tempo", -1, "tempo"),
    ("izmir-tempo", "TÜRKİYE", "İzmir Tempo", -1, "tempo"),
    ("kocaeli-tempo", "TÜRKİYE", "Kocaeli Tempo", -1, "tempo"),
    ("sanliurfa-tempo", "TÜRKİYE", "Şanlıurfa Tempo", -1, "tempo"),
    ("chelmsford", "İNGİLTERE", "Chelmsford City", 0, "uk"),
    ("southwell", "İNGİLTERE", "Southwell", 0, "uk"),
    ("newcastle", "İNGİLTERE", "Newcastle", 0, "uk"),
    ("wolverhampton", "İNGİLTERE", "Wolverhampton", 0, "uk"),
    ("enstantane-secili-yorumlar", "ABD", "Enstantane Seçili Yorumlar", 1, "secili"),
    ("belmont-park", "ABD", "Belmont Park", 1, "abd"),
    ("charles-town", "ABD", "Charles Town", 1, "abd"),
    ("del-mar", "ABD", "Del Mar", 1, "abd"),
    ("fair-grounds", "ABD", "Fair Grounds", 1, "abd"),
    ("gulfstream", "ABD", "Gulfstream Park", 1, "abd"),
    ("laurel-park", "ABD", "Laurel Park", 1, "abd"),
    ("oaklawn-park", "ABD", "Oaklawn Park", 1, "abd"),
    ("penn-national", "ABD", "Penn National", 1, "abd"),
    ("turf-paradise", "ABD", "Turf Paradise", 1, "abd"),
    ("turfway-park", "ABD", "Turfway Park", 1, "abd"),
    ("woodbine", "KANADA", "Woodbine", 2, "abd"),
    ("pornichet", "FRANSA", "Pornichet", 3, "fr"),
    ("chantilly", "FRANSA", "Chantilly", 3, "fr"),
]

ACIKLAMA = {
    "uk": "Geegeez özeti, ATR Expert View ve 1-2-3, ATR pacechart wire adayı, Oddschecker oranları ve OLBG at yorumları.",
    "abd": "Enstantane kart: M/L ve canlı oranlar, E hız figürleri, Beyer son 3, DRF seçim/yorum, sınıf ve claim/purse hareketi.",
    "fr": "Canalturf / ZEturf / Equidia yorumları, banko ve Oddschecker oran tablosu.",
    "spoody": "Eski ve yeni sistem yan yana: erken hız, kapanış hızı, genel hız ve son 5 Spoody figürü.",
    "tempo": "400 metrede lider olma ihtimali, koşu stilleri, erken ve kapanış hızı.",
    "istat": "Galop puanı, gözden kaçmasın listesi, jokey/antrenör ve dönüş istatistikleri, kazanma şansı.",
    "kilit": "Son yarışında kilit yarıştan çıkan atlar: o yarıştaki farkına göre güçlü, orta, zayıf ve elenenler.",
    "sinyal": "Türkiye programı için değişen antrenör ve başarılı jokey tercihi sinyalleri; jokeylerin toplam ve 14/30/90 günlük galibiyet sayıları.",
    "secili": "Enstantane raporlarındaki DRF yorumları arasından seçilen, hikâyesi güçlü ve ikna edici yorumlar.",
}

ULKE_SIRASI = {"TÜRKİYE": -1, "İNGİLTERE": 0, "ABD": 1, "KANADA": 2, "FRANSA": 3}
ULKE_ADI = {"TÜRKİYE": "Türkiye", "İNGİLTERE": "İngiltere", "ABD": "ABD", "KANADA": "Kanada", "FRANSA": "Fransa", "DİĞER": "Diğer"}


def pist_bilgisi(slug: str):
    temel = re.sub(r"_\d+-\d+(?:_yorum)?$", "", slug)
    for onek, ulke, pist, sira, tur in PISTLER:
        if temel.startswith(onek):
            return ulke, pist, sira, tur
    return "DİĞER", temel.replace("-", " ").replace("_", " ").title(), 9, "diger"


def raporlari_topla() -> list[dict]:
    yollar = {}
    for f in list(KAYNAK.glob("20??-??-??_*.html")) + list(RAPOR.glob("20??-??-??_*.html")):
        yollar.setdefault(f.name, f)
    dosyalar = []
    for name, f in yollar.items():
        m = re.match(r"^(\d{4})-(\d{2})-(\d{2})_([^.]+)\.html$", name)
        if not m:
            continue
        tarih = date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        slug = m.group(4)
        aralik = re.search(r"_(\d+-\d+)(?:_yorum)?$", slug)
        ulke, pist, sira, tur = pist_bilgisi(slug)
        dosyalar.append({
            "dosya": f,
            "kaynak": "kaynak" if f.parent == KAYNAK else "arsiv",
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
    # Arşiv kuralı (madde 60): site raporları silinmez; tüm raporlar listelenir.
    dosyalar.sort(key=lambda d: (-d["tarih"].toordinal(), d["sira"], d["pist"], d["dosya"].name))
    return dosyalar


def tarih_tr(d: date) -> str:
    return f"{d.day} {AYLAR[d.month]} {d.year}"


def kart(r: dict) -> str:
    xr = "-xr_" in r["dosya"].name
    baslik = ("X Analizi · " if xr else "") + f"{r['pist']} {tarih_tr(r['tarih'])}"
    if r["aralik"]:
        baslik += f", {r['aralik']}. Koşular"
    if r["yorum"]:
        baslik += ", Yorum"
    aciklama = ("X (Twitter) kaynaklı yorumlu analiz ve tahminler." if xr
                else ACIKLAMA.get(r["tur"], "Güncel yarış raporu."))
    return (
        f'<article class="card" data-ulke="{html.escape(r["ulke"])}">\n'
        f'  <div class="meta"><span class="tag">{html.escape(ULKE_ADI.get(r["ulke"], r["ulke"]))}</span><span>{tarih_tr(r["tarih"])}</span></div>\n'
        f'  <h3><a href="rapor/{html.escape(r["dosya"].name)}">{html.escape(baslik)}</a></h3>\n'
        f'  <p class="desc">{html.escape(aciklama)}</p>\n'
        f'</article>\n'
    )


def sayfa(baslik: str, aciklama: str, govde: str, aktif: str, script: str = "") -> str:
    def menu(href: str, ad: str, key: str) -> str:
        aktif_attr = ' aria-current="page"' if key == aktif else ""
        return f'<li><a href="{href}"{aktif_attr}>{ad}</a></li>'

    return f'''<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(baslik)}</title>
  <meta name="description" content="{html.escape(aciklama)}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@500;600&amp;family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&amp;family=IBM+Plex+Mono:wght@400;500&amp;display=swap" rel="stylesheet">
  <link rel="stylesheet" href="css/style.css">
{GATE_HEAD}</head>
<body>
  <a class="skip" href="#main">İçeriğe geç</a>
  <header class="masthead">
    <div class="container masthead__top">
      <a class="wordmark" href="index.html" aria-label="Spoodyman Global ana sayfa">SPOODY<span>MAN</span> <small>Global</small></a>
      <p class="edition">Yabancı raporlar<span>Ücretsiz günlük analiz</span></p>
    </div>
    <div class="container masthead__nav">
      <nav aria-label="Ana menü">
        <ul class="nav-links">
          {menu("index.html", "Ana Sayfa", "ana")}
          {menu("raporlar.html", "Raporlar", "raporlar")}
          {menu("hakkinda.html", "Hakkında", "hakkinda")}
          <li><a href="{ANA_SITE}" target="_blank" rel="noopener">Türkiye Raporları</a></li>
        </ul>
      </nav>
      <a class="today" href="index.html#raporlar">Yayındaki raporlar</a>
    </div>
  </header>

{govde}

  <footer class="site-footer">
    <div class="container footer-grid">
      <p class="footer-wordmark">SPOODY<span>MAN</span> <small>Global</small></p>
      <ul class="footer-links">
        <li><a href="index.html">Ana Sayfa</a></li>
        <li><a href="raporlar.html">Raporlar</a></li>
        <li><a href="hakkinda.html">Hakkında</a></li>
        <li><a href="{ANA_SITE}" target="_blank" rel="noopener">Türkiye Raporları</a></li>
      </ul>
      <div class="footer-legal">
        <p>© 2026 Spoodyman Global. İçerikler bilgilendirme amaçlıdır, bahis önerisi içermez.</p>
        <p>İletişim: <a href="mailto:spoodymann@gmail.com">spoodymann@gmail.com</a></p>
      </div>
    </div>
  </footer>
{script}</body>
</html>
'''


def ana_sayfa(raporlar: list[dict]) -> str:
    kartlar = "".join(kart(r) for r in raporlar[:8])
    ulke_sayisi = len({r["ulke"] for r in raporlar})
    if len(raporlar) >= 2:
        gun = f"{tarih_tr(min(r['tarih'] for r in raporlar))} ile {tarih_tr(max(r['tarih'] for r in raporlar))}"
    elif raporlar:
        gun = tarih_tr(raporlar[0]["tarih"])
    else:
        gun = "Yayın yok"
    govde = f'''  <main id="main">
    <section class="hero" aria-labelledby="sayfa-baslik">
      <div class="container hero__grid">
        <h1 id="sayfa-baslik">Yabancı at yarışı raporları</h1>
        <p class="lead">İngiltere, ABD, Kanada ve Fransa için form, tempo ve hız figürü analizleri.</p>
        <p class="hero__action"><a href="#raporlar">Raporlara git</a></p>
      </div>
    </section>

    <section class="index" id="raporlar" aria-labelledby="raporlar-baslik">
      <div class="container">
        <div class="section-head">
          <h2 id="raporlar-baslik">Yayındaki raporlar</h2>
          <p class="section-note">Son iki gün.</p>
        </div>
        <div class="cards-grid">
{kartlar}
        </div>
        <p class="more"><a href="raporlar.html">Tüm raporları gör</a></p>
      </div>
    </section>

    <section class="band band--ink" aria-label="Yayın bilgileri">
      <div class="container">
        <div class="facts facts--four">
          <div class="fact"><b class="num">{len(raporlar)}</b><span>Yayındaki rapor</span></div>
          <div class="fact"><b class="num">{ulke_sayisi}</b><span>Ülke</span></div>
          <div class="fact"><b class="fact-date">{html.escape(gun)}</b><span>Yayın aralığı</span></div>
          <div class="fact"><b class="num">0₺</b><span>Abonelik yok</span></div>
        </div>
      </div>
    </section>

    <section class="guides" aria-labelledby="turler-baslik">
      <div class="container">
        <div class="section-head">
          <h2 id="turler-baslik">Rapor türleri</h2>
          <p class="section-note">Ülkeye göre.</p>
        </div>
        <div class="guide-list">
          <article class="guide-row">
            <h3>İngiltere</h3>
            <p>Geegeez özeti, ATR Expert View ve 1-2-3, ATR pacechart ile wire adayı, OLBG at bazlı yorumlar.</p>
          </article>
          <article class="guide-row">
            <h3>ABD ve Kanada</h3>
            <p>Enstantane kart, E hız figürleri, DRF Beyer ve analist seçimleri, sınıf ve claim/purse hareketi.</p>
          </article>
          <article class="guide-row">
            <h3>Fransa</h3>
            <p>Canalturf, ZEturf ve Equidia yorumları, banko ve gerçek popüler bahis oranları.</p>
          </article>
        </div>
      </div>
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
    govde = f'''  <main id="main">
    <section class="hero" aria-labelledby="sayfa-baslik">
      <div class="container hero__grid">
        <h1 id="sayfa-baslik">Tüm raporlar</h1>
        <p class="lead">En güncel yabancı yarış raporları, en yeniden eskiye.</p>
      </div>
    </section>

    <section class="index" aria-labelledby="raporlar-baslik">
      <div class="container">
        <div class="section-head">
          <h2 id="raporlar-baslik">Yayındaki raporlar</h2>
          <p class="section-note">Son iki gün.</p>
        </div>
        <div class="filter-bar" role="group" aria-label="Ülkeye göre filtrele">
          <button class="active" data-ulke="TUMU">Tümü ({len(raporlar)})</button>
          <button data-ulke="İNGİLTERE">İngiltere</button>
          <button data-ulke="ABD">ABD</button>
          <button data-ulke="KANADA">Kanada</button>
          <button data-ulke="FRANSA">Fransa</button>
          <button data-ulke="TÜRKİYE">Türkiye</button>
        </div>
        <div class="cards-grid">
{kartlar}
        </div>
      </div>
    </section>
  </main>
'''
    return sayfa("Raporlar | Spoodyman Global",
                 "Yabancı at yarışı raporlarının tamamı: İngiltere, ABD, Kanada ve Fransa.",
                 govde, "raporlar", script)


def hakkinda_sayfasi() -> str:
    govde = f'''  <main id="main" class="about">
    <div class="container">
      <div class="about__grid">
        <header class="about__head">
          <h1>Hakkında</h1>
          <p class="lead">Yurt dışı at yarışlarını Türkçe takip edenler için bağımsız bir rapor arşivi.</p>
        </header>

        <article class="about__body">
          <p>Türkiye raporları <a href="https://spoodymann.github.io/spoodymann/" target="_blank" rel="noopener">Spoodyman</a> sitesinde yayınlanır.</p>

          <h2 id="kaynaklar">Kaynaklar</h2>
          <ul>
            <li><strong>İngiltere:</strong> Geegeez, At The Races (Expert View, 1-2-3 ve pacechart), OLBG, Oddschecker.</li>
            <li><strong>ABD &amp; Kanada:</strong> Equibase Entries Plus, DRF (Beyer, Analysis &amp; Picks, Key Race, Positive ROI), TJK programı, Oddschecker.</li>
            <li><strong>Fransa:</strong> Canalturf, ZEturf, Equidia, ParisTurf ve Oddschecker.</li>
          </ul>

          <h2 id="okuma">Raporları Nasıl Okumalı?</h2>
          <p>Her rapor kendi biçiminde kilitlidir. İngiltere raporlarında <strong>wire adayı</strong> At The Races pacechart beklenen konumundan (1-10) türetilir; analist yorumu yalnızca ikincil teyittir. ABD enstantane raporlarında satır sırası sabah hattına (M/L) göredir; canlı oran yalnızca Oran sütununda görünür. Kırmızı satırlar Oddschecker “Most Popular Bets” verisidir; tahminci oyları ayrı ve mavi gösterilir.</p>

          <h2 id="politika">İçerik Politikamız</h2>
          <ul>
            <li>Raporlar tamamen ücretsizdir; abonelik ya da ödeme talep etmeyiz.</li>
            <li>Yayınlanan içerikler bilgilendirme amaçlıdır, bahis önerisi içermez.</li>
            <li>Yalnızca son iki günün raporları yayında kalır; eski raporlar arşivlenmez.</li>
          </ul>
        </article>

        <aside class="about__aside" aria-labelledby="icindekiler">
          <h2 id="icindekiler">İçindekiler</h2>
          <ol>
            <li><a href="#kaynaklar">Kaynaklar</a></li>
            <li><a href="#okuma">Raporları Nasıl Okumalı?</a></li>
            <li><a href="#politika">İçerik Politikamız</a></li>
          </ol>
        </aside>
      </div>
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

    kaynak_css = None
    for ad in ("spoodyman", "spoodymann"):
        aday = KOK.parent / ad / "css" / "style.css"
        if aday.exists():
            kaynak_css = aday
            break
    if kaynak_css is None:
        kaynak_css = Path(r"C:\Users\Monster\OneDrive\Belgeler\GitHub\spoodyman\css\style.css")
    if kaynak_css.exists():
        for ad in ("style.css", "tokens.css", "base.css"):
            kaydet = kaynak_css.parent / ad
            if kaydet.exists():
                shutil.copyfile(kaydet, KOK / "css" / ad)
    css_yolu = KOK / "css" / "style.css"
    ek = """
/* ===== Spoodyman Global ek stilleri ===== */
.wordmark small{font-family:var(--font-body);font-size:var(--text-sm);font-weight:500;letter-spacing:0;color:var(--color-paper-3)}
.footer-wordmark small{font-family:var(--font-body);font-size:var(--text-sm);font-weight:500;letter-spacing:0;color:var(--color-muted)}
.footer-legal p+p{margin-top:var(--space-xs)}
.footer-legal a{color:var(--color-ink);text-decoration:underline;text-decoration-color:var(--color-accent);text-underline-offset:0.16em}
strong{font-weight:500}
.facts--four{grid-template-columns:repeat(4,minmax(0,1fr))}
.fact b.fact-date{font-family:var(--font-display);font-size:var(--text-lg);font-weight:500;letter-spacing:-0.01em;line-height:1.2}
.filter-bar{display:flex;flex-wrap:wrap;gap:var(--space-lg);margin-block:var(--space-lg) var(--space-md)}
.filter-bar button{min-height:44px;padding:0 var(--space-xs);border:0;border-bottom:var(--rule-bar) solid transparent;background:transparent;color:var(--color-muted);font:500 var(--text-sm)/1.4 var(--font-body);cursor:pointer}
.filter-bar button:hover{color:var(--color-ink)}
.filter-bar button:active{color:var(--color-ink-2)}
.filter-bar button.active{color:var(--color-ink);border-bottom-color:var(--color-accent)}
.filter-bar button:disabled{opacity:0.55;cursor:not-allowed}
@media (max-width:60rem){.facts--four{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:40rem){.facts--four{grid-template-columns:minmax(0,1fr)}}
"""
    if css_yolu.exists():
        icerik = css_yolu.read_text(encoding="utf-8")
        if "/* ===== Spoodyman Global ek stilleri ===== */" not in icerik:
            with open(css_yolu, "a", encoding="utf-8") as f:
                f.write("\n" + ek)

    # Kalıcı kural (AGENTS.md madde 60): site arşivi silinmez; tüm raporlar kalır.
    for r in raporlar:
        if r.get("kaynak") == "kaynak":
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
