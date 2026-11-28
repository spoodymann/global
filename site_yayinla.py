"""Spoodyman Global — rapor üretildiğinde/güncellendiğinde otomatik yayın.

Tetikleyici, kaynak klasördeki rapor_temizle.temizle_sessiz() içinden çağrılır.
Görev: site_uret.py ile rapor listesini yeniden üret, değişiklik varsa commit + push.
Aynı anda birden fazla rapor üretilse de tek turda toplanır (kilit + bekleyen bayrağı).

Kullanım:
    python site_yayinla.py            # senkronize et ve push yap
    python site_yayinla.py --dene     # üret + commit, push yapma
"""

from __future__ import annotations

import json
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

KOK = Path(__file__).resolve().parent
URETICI = KOK / "site_uret.py"
KILIT = KOK / "_yayin.lock"
BEKLEYEN = KOK / "_yayin_pending.txt"
LOG = KOK / "_yayin_log.txt"
GIT_AD = "spoodymann"
GIT_MAIL = "spoodymann@gmail.com"
KILIT_YAS = 600  # saniye; eski kilit dosyası bu süre sonra geçersiz sayılır


def kaydet(mesaj: str) -> None:
    satir = f"{datetime.now():%Y-%m-%d %H:%M:%S}  {mesaj}"
    print(satir)
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(satir + "\n")
        satirlar = LOG.read_text(encoding="utf-8", errors="replace").splitlines()
        if len(satirlar) > 400:
            LOG.write_text("\n".join(satirlar[-400:]) + "\n", encoding="utf-8")
    except Exception as exc:  # noqa: BLE001
        print("LOG: yazilamadi ->", exc)


def _komut(args: list[str]) -> tuple[int, str]:
    p = subprocess.run(
        args, cwd=str(KOK), capture_output=True, text=True,
        encoding="utf-8", errors="replace",
    )
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def _kilit_al() -> bool:
    if KILIT.exists():
        try:
            ver = json.loads(KILIT.read_text(encoding="utf-8"))
            if time.time() - float(ver.get("t", 0)) < KILIT_YAS:
                return False
        except Exception:  # noqa: BLE001
            pass
        try:
            KILIT.unlink()
        except OSError:
            return False
    try:
        KILIT.write_text(json.dumps({"t": time.time(), "pid": __import__("os").getpid()}), encoding="utf-8")
        return True
    except OSError:
        return False


def _kilit_birak() -> None:
    try:
        KILIT.unlink()
    except OSError:
        pass


def _bayrak_kaldir() -> None:
    try:
        BEKLEYEN.unlink()
    except OSError:
        pass


def _bayrak_var() -> bool:
    return BEKLEYEN.exists()


def _tek_tur(dene: bool) -> bool:
    try:
        KILIT.write_text(json.dumps({"t": time.time(), "pid": __import__("os").getpid()}), encoding="utf-8")
    except OSError:
        pass

    kod, cikti = _komut([sys.executable, str(URETICI)])
    if kod != 0:
        kaydet(f"URETIM HATA (kod {kod}): {cikti.strip()[-400:]}")
        return False
    for satir in cikti.splitlines():
        if satir.startswith("SITE TEMIZLIK:"):
            kaydet(satir.strip())

    _komut(["git", "add", "-A"])
    kod, cikti = _komut(["git", "status", "--porcelain"])
    if kod != 0:
        kaydet(f"GIT STATUS HATA: {cikti.strip()[-300:]}")
        return False
    if not cikti.strip():
        # 28.11.2026: kilit/@trigger nedeniyle commit atilip push yapilmamis
        # olabilir. Calisma agacinda degisiklik yoksa bekleyen commitleri de
        # gönder; aksi hâlde yerel rapor güncelken site eski kalır (kural 43).
        kod, cikti = _komut(["git", "rev-list", "--count", "origin/main..HEAD"])
        if kod == 0 and cikti.strip().isdigit() and int(cikti.strip()) > 0:
            kod, cikti = _komut(["git", "push", "origin", "main"])
            if kod == 0:
                kaydet("Bekleyen commit push edildi.")
            else:
                kaydet(f"PUSH HATA (bekleyen commit): {cikti.strip()[-400:]}")
                return False
        else:
            kaydet("Degisiklik yok, push yapilmadi.")
        return True

    mesaj = "Otomatik rapor yayini: " + datetime.now().strftime("%Y-%m-%d %H:%M")
    kod, cikti = _komut([
        "git", "-c", f"user.name={GIT_AD}", "-c", f"user.email={GIT_MAIL}",
        "commit", "-m", mesaj,
    ])
    if kod != 0:
        kaydet(f"COMMIT HATA: {cikti.strip()[-400:]}")
        return False
    kaydet("Commit: " + mesaj)

    if dene:
        kaydet("DENE: push atlandi.")
        return True
    kod, cikti = _komut(["git", "push", "origin", "main"])
    if kod != 0:
        kaydet(f"PUSH HATA: {cikti.strip()[-400:]}")
        return False
    kaydet("Yayin tamam: https://spoodymann.github.io/global/")
    return True


def tetikle(dene: bool = False) -> None:
    try:
        BEKLEYEN.write_text(str(time.time()), encoding="utf-8")
    except OSError:
        pass
    if not _kilit_al():
        return  # meşgul olan tur bayrağı görüp bir kez daha çalışacak

    try:
        for _ in range(6):
            _bayrak_kaldir()
            _tek_tur(dene)
            if not _bayrak_var():
                break
    finally:
        _kilit_birak()


def main() -> int:
    tetikle(dene="--dene" in sys.argv)
    return 0


if __name__ == "__main__":
    sys.exit(main())
