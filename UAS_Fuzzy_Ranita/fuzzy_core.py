# fuzzy_core.py

def trimf(x, a, b, c):
    """Fungsi keanggotaan segitiga."""
    if x == b:
        return 1.0
    if x <= a or x >= c:
        return 0.0
    if x < b:
        return (x - a) / (b - a)
    return (c - x) / (c - b)


def trapmf(x, a, b, c, d):
    """Fungsi keanggotaan trapesium, termasuk bentuk bahu."""
    if x < a or x > d:
        return 0.0
    if b <= x <= c:
        return 1.0
    if a <= x < b:
        return 1.0 if a == b else (x - a) / (b - a)
    if c < x <= d:
        return 1.0 if c == d else (d - x) / (d - c)
    return 0.0


def fuzzifikasi_nilai(nilai):
    return {
        "rendah": trapmf(nilai, 0, 0, 7, 11),
        "sedang": trimf(nilai, 8, 12, 16),
        "tinggi": trapmf(nilai, 13, 17, 20, 20),
    }


def fuzzifikasi_studytime(jam):
    return {
        "kurang_2_jam": trapmf(jam, 0.5, 0.5, 1, 1.5),
        "2_5_jam": trimf(jam, 1, 2, 3),
        "5_10_jam": trimf(jam, 2, 3, 4),
        "lebih_10_jam": trapmf(jam, 3.5, 4, 4, 4.5),
    }


PENYESUAIAN_STUDYTIME = {
    "kurang_2_jam": -0.25,
    "2_5_jam": 0.0,
    "5_10_jam": 0.50,
    "lebih_10_jam": 0.75,
}


def fuzzifikasi_absensi(absensi):
    return {
        "rendah": trapmf(absensi, 0, 0, 2, 6),
        "sedang": trimf(absensi, 3, 10, 20),
        "tinggi": trapmf(absensi, 12, 25, 75, 75),
    }


def keanggotaan_output(nilai):
    return {
        "sangat_rendah": trapmf(nilai, 0, 0, 3, 7),
        "rendah": trimf(nilai, 4, 7, 10),
        "sedang": trimf(nilai, 7, 10, 13),
        "tinggi": trimf(nilai, 10, 13, 16),
        "sangat_tinggi": trapmf(nilai, 13, 17, 20, 20),
    }


def tentukan_keluaran(g1, g2, absensi):
    """
    Menentukan konsekuen aturan dari indeks fuzzy:
    rendah = 0, sedang = 1, tinggi = 2.

    G1 dan G2 menentukan konsekuen utama, sedangkan absensi menjadi faktor
    pendukung negatif. Studytime menggeser himpunan keluaran Mamdani.
    """

    indeks = {
        "rendah": 0,
        "sedang": 1,
        "tinggi": 2,
    }

    skor = (
        indeks[g1]
        + indeks[g2]
        - 0.20 * (indeks[absensi] - 1)
    )

    konsekuen = [
        "sangat_rendah",
        "rendah",
        "sedang",
        "tinggi",
        "sangat_tinggi",
    ]
    batas = (0.5, 1.5, 2.5, 3.5)
    posisi = sum(skor >= nilai_batas for nilai_batas in batas)
    return konsekuen[posisi]


def proses_fuzzy(nilai_g1, nilai_g2, studytime, absensi):
    # Tahap 1: Fuzzifikasi
    g1 = fuzzifikasi_nilai(nilai_g1)
    g2 = fuzzifikasi_nilai(nilai_g2)
    belajar = fuzzifikasi_studytime(studytime)
    hadir = fuzzifikasi_absensi(absensi)

    # Tahap 2: Inferensi dan agregasi
    output = [0.0 for _ in range(201)]

    kategori = ["rendah", "sedang", "tinggi"]
    kategori_studytime = [
        "kurang_2_jam",
        "2_5_jam",
        "5_10_jam",
        "lebih_10_jam",
    ]

    for k1 in kategori:
        for k2 in kategori:
            for kb in kategori_studytime:
                for ka in kategori:

                    kekuatan = min(
                        g1[k1],
                        g2[k2],
                        belajar[kb],
                        hadir[ka],
                    )

                    if kekuatan == 0:
                        continue

                    hasil = tentukan_keluaran(k1, k2, ka)
                    pergeseran = PENYESUAIAN_STUDYTIME[kb]

                    for i in range(201):
                        x = i / 10
                        mu = keanggotaan_output(x - pergeseran)[hasil]

                        # Implikasi Mamdani menggunakan MIN
                        output[i] = max(
                            output[i],
                            min(kekuatan, mu),
                        )

    # Tahap 3: Defuzzifikasi dengan metode centroid
    pembilang = 0.0
    penyebut = 0.0

    for i in range(201):
        x = i / 10
        pembilang += x * output[i]
        penyebut += output[i]

    if penyebut == 0:
        nilai_akhir = 0.0
    else:
        nilai_akhir = pembilang / penyebut

    # Tahap 4: Menentukan kategori hasil
    if nilai_akhir < 8:
        kategori_hasil = "Rendah"
    elif nilai_akhir < 14:
        kategori_hasil = "Sedang"
    else:
        kategori_hasil = "Tinggi"

    return {
        "nilai": round(nilai_akhir, 2),
        "kategori": kategori_hasil,
    }