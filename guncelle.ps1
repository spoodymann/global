$ErrorActionPreference = "Stop"
$kok = Split-Path -Parent $MyInvocation.MyCommand.Path

python (Join-Path $kok "site_uret.py")
git -C $kok add -A

$degisim = git -C $kok status --porcelain
if ($degisim) {
    $mesaj = "Raporlar guncellendi: " + (Get-Date -Format "yyyy-MM-dd HH:mm")
    git -C $kok -c user.name=spoodymann -c user.email=spoodymann@gmail.com commit -m $mesaj
    git -C $kok push origin main
    Write-Host "Site yayina alindi: https://spoodymann.github.io/global/"
} else {
    Write-Host "Degisiklik yok, push yapilmadi."
}
