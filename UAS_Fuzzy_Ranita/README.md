# Estimasi Prestasi Akademik Siswa (Fuzzy Mamdani)

## Masalah yang diselesaikan
Membantu mengestimasi nilai akhir dan kategori prestasi akademik siswa (**Rendah**, **Sedang**, atau **Tinggi**) berdasarkan nilai periode pertama (`G1`), nilai periode kedua (`G2`), kategori waktu belajar mingguan (`studytime`), dan jumlah ketidakhadiran (`absences`) menggunakan metode Fuzzy Mamdani.

## Dataset
Sumber: `student-mat.csv` (UCI Student Performance dataset)   Lisensi: Cantumkan lisensi/tautan dataset terbuka yang digunakan   Jumlah data: Isi sesuai jumlah baris pada `student-mat.csv`

## Metode
Fuzzy Mamdani (`fuzzy_core.py`) yang dihubungkan ke antarmuka web (`app.py`): fuzzifikasi input (`G1`, `G2`, `studytime`, `absences`) memakai fungsi `trimf` dan `trapmf`, penentuan konsekuen & penyesuaian `studytime`, inferensi/agregasi Mamdani (`min` dan `max`), serta defuzzifikasi *centroid* (`0.0–20.0`) menjadi kategori **Rendah** (`< 8`), **Sedang** (`8` sampai `< 14`), atau **Tinggi** (`>= 14`).

## Hasil & evaluasi
Tabel uji kasus verifikasi sistem berbasis aturan (`proses_fuzzy`):

| No | G1 | G2 | Studytime | Absences | Estimasi Nilai | Kategori | Catatan Skenario |
| :- | :-: | :-: | :-: | :-: | :-: | :- | :- |
| 1 | 12 | 13 | 4 (>10 jam) | 2 | 13.0 | Sedang | Nilai menengah-naik, belajar rutin, absen rendah |
| 2 | 6 | 7 | 1 (<2 jam) | 20 | ... | ... | Isi hasil pengujian nilai rendah & absen tinggi |
| 3 | 17 | 18 | 3 (5–10 jam) | 0 | ... | ... | Isi hasil pengujian nilai tinggi & tanpa absen |

## Cara menjalankan
python app.py
(Buka http://127.0.0.1:8000 di browser; pastikan dependensi seperti Django sudah terpasang.)

## Refleksi singkat
- Berhasil: Input data, validasi rentang, perhitungan Fuzzy Mamdani, hasil nilai/kategori, dan grafik perbandingan berjalan dengan baik.
- Keterbatasan: Aturan dan batas fungsi keanggotaan masih manual, serta antarmuka web memakai Django.
- Rencana perbaikan: Menyesuaikan parameter/aturan berdasarkan analisis data yang lebih luas dan menambah tampilan penjelasan aturan aktif.