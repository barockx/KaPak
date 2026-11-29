"""Perbarui tarif bunga KMK di aturan.json dari situs DJSEF Kemenkeu.

Dijalankan otomatis oleh GitHub Actions (.github/workflows/kmk.yml).
Hanya memakai pustaka bawaan Python. Bulan yang KMK-nya belum terbit dilewati.
"""
import datetime as dt
import html
import json
import re
import sys
import urllib.request
from pathlib import Path

BERKAS = Path(__file__).resolve().parent.parent / "aturan.json"
SUMBER = "https://fiskal.kemenkeu.go.id/informasi-publik/kmk-tarif-bunga?date={ym}-01"
BULAN = ["januari", "februari", "maret", "april", "mei", "juni", "juli", "agustus",
         "september", "oktober", "november", "desember"]


def teks(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (KaPak updater; +https://github.com)"})
    with urllib.request.urlopen(req, timeout=40) as r:
        raw = r.read().decode("utf-8", "replace")
    raw = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", raw)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw)))


def urai(t, ym):
    """Ambil nomor KMK dan tarif Pasal 8(2)/(2a), 9(2a)/(2b), 14(3) untuk bulan ym."""
    y, m = int(ym[:4]), int(ym[5:])
    k = re.search(r"KMK Nomor\s+(\S+)", t)
    per = re.search(r"Tanggal berlaku:\s*(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})", t)
    tarif = re.search(r"Pasal 14 ayat \(3\)\s*([0-9]+,[0-9]+)\s*%", t)
    if not (k and per and tarif):
        return None
    if per.group(2).lower() != BULAN[m - 1] or int(per.group(3)) != y:
        return None  # halaman menampilkan bulan lain: KMK bulan ini belum terbit
    nomor = k.group(1).replace("_", "/")
    if nomor.upper().startswith("488/KM.10/2021"):
        nomor = "488/KMK.010/2021"
    return {"r": float(tarif.group(1).replace(",", ".")), "k": nomor, "cek": True}


def main():
    data = json.loads(BERKAS.read_text(encoding="utf-8"))
    kmk = data.setdefault("kmk", {})
    hari = dt.date.today()
    target = []
    for geser in (-1, 0, 1):
        b = hari.month - 1 + geser
        target.append(f"{hari.year + b // 12}-{b % 12 + 1:02d}")
    berubah = []
    for ym in target:
        lama = kmk.get(ym)
        if lama and lama.get("cek") and lama.get("k"):
            continue
        try:
            hasil = urai(teks(SUMBER.format(ym=ym)), ym)
        except Exception as e:  # jaringan atau situs bermasalah: coba lagi besok
            print(f"{ym}: gagal mengambil ({e})")
            continue
        if not hasil:
            print(f"{ym}: KMK belum terbit")
            continue
        if lama != hasil:
            kmk[ym] = hasil
            berubah.append(f"{ym} {hasil['r']}% (KMK {hasil['k']})")
    if not berubah:
        print("Tidak ada perubahan.")
        return 0
    data["kmk"] = dict(sorted(kmk.items()))
    versi = hari.strftime("%Y.%m.%d")
    if str(data.get("versi", "")) >= versi:
        versi = str(data["versi"]) + "k"
    data["versi"], data["tanggal"] = versi, hari.isoformat()
    BERKAS.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("Diperbarui: " + "; ".join(berubah))
    return 0


if __name__ == "__main__":
    sys.exit(main())
