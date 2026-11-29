# KaPak – Kalkulator Pajak

Aplikasi web untuk menghitung PPh Badan dan Orang Pribadi, penyusutan dan amortisasi (PMK 72/2023), kenaikan dan pengurangan angsuran PPh Pasal 25, simulasi STP, serta direktori aturan perpajakan.

## Cara memakai

Buka alamat GitHub Pages repositori ini, lalu pilih **Pasang aplikasi** di header, atau **Tambahkan ke layar utama** di HP. Setelah dipasang, KaPak tetap bisa dipakai tanpa internet.

Semua isian dan arsip tersimpan di perangkat masing-masing (browser). Tidak ada data Wajib Pajak yang dikirim ke server.

## Pembaruan otomatis

| Yang diperbarui | Caranya |
|---|---|
| Aplikasi | Setiap dibuka saat online, KaPak memakai versi terbaru dari repositori ini. |
| Tarif bunga KMK | GitHub Actions (`.github/workflows/kmk.yml`) memeriksa situs DJSEF Kemenkeu setiap hari dan memperbarui `aturan.json`. |
| Hari libur, relaksasi, direktori aturan | Diperbarui di `aturan.json` (tugas mingguan atau manual). |

## Isi repositori

- `index.html` – aplikasi
- `aturan.json` – paket aturan: tarif KMK, hari libur, jatuh tempo, relaksasi, dan direktori aturan
- `sw.js`, `manifest.webmanifest`, `icons/` – supaya bisa dipasang dan dipakai offline
- `lib/` – pustaka pembuat PDF (jsPDF 2.5.1, jsPDF-AutoTable 3.8.2)
- `tools/update_kmk.py` – pengambil tarif KMK otomatis

Hasil hitung adalah alat bantu kerja; selalu cocokkan dengan peraturan resmi.
