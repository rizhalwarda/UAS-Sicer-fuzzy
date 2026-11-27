# app.py

import json
import sys

from django.conf import settings

# Konfigurasi Django dalam satu file
if not settings.configured:
    settings.configure(
        DEBUG=True,
        SECRET_KEY="uas-fuzzy-secret-key",
        ROOT_URLCONF="app",
        ALLOWED_HOSTS=["127.0.0.1", "localhost"],
        MIDDLEWARE=[],
        INSTALLED_APPS=[],
        DEFAULT_CHARSET="utf-8",
    )

import django
django.setup()

from django.http import HttpResponse, JsonResponse
from django.urls import path
from django.views.decorators.csrf import csrf_exempt
from django.core.wsgi import get_wsgi_application

from fuzzy_core import proses_fuzzy


HTML = """
<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Estimasi Prestasi Akademik Siswa</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.7/dist/chart.umd.min.js"></script>

    <style>
        * {
            box-sizing: border-box;
        }

        body {
            margin: 0;
            padding: 30px 15px;
            font-family: Arial, sans-serif;
            background: #f1f5f9;
            color: #1e293b;
        }

        .container {
            max-width: 650px;
            margin: auto;
            background: white;
            padding: 30px;
            border-radius: 12px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.08);
        }

        h1 {
            text-align: center;
            color: #1d4ed8;
            font-size: 25px;
            margin-bottom: 10px;
        }

        .deskripsi {
            text-align: center;
            color: #64748b;
            margin-bottom: 30px;
            line-height: 1.5;
        }

        label {
            display: block;
            margin-top: 18px;
            margin-bottom: 8px;
            font-weight: bold;
        }

        input, select {
            width: 100%;
            padding: 12px;
            border: 1px solid #cbd5e1;
            border-radius: 7px;
            font-size: 15px;
        }

        button {
            width: 100%;
            margin-top: 25px;
            padding: 13px;
            background: #2563eb;
            color: white;
            border: none;
            border-radius: 7px;
            font-size: 16px;
            font-weight: bold;
            cursor: pointer;
        }

        button:hover {
            background: #1d4ed8;
        }

        .hasil {
            margin-top: 25px;
            padding: 20px;
            background: #eff6ff;
            border-radius: 9px;
            border-left: 5px solid #2563eb;
        }

        .hasil h2 {
            margin-top: 0;
            color: #1d4ed8;
        }

        .grafik {
            position: relative;
            height: 320px;
            margin-top: 20px;
        }

        .nilai {
            font-size: 32px;
            font-weight: bold;
            margin: 10px 0;
        }

        .error {
            margin-top: 20px;
            padding: 12px;
            background: #fee2e2;
            color: #991b1b;
            border-radius: 7px;
        }

        .catatan {
            margin-top: 25px;
            font-size: 13px;
            color: #64748b;
            line-height: 1.5;
        }
    </style>
</head>

<body>
    <div class="container">

        <h1>Estimasi Prestasi Akademik Siswa</h1>

        <p class="deskripsi">
            Masukkan informasi akademik siswa untuk mengetahui
            estimasi kategori prestasi menggunakan metode Fuzzy Mamdani.
        </p>

        <form id="formEstimasi" method="POST">

            <label>Nilai Periode Pertama (G1)</label>
            <input
                type="number"
                name="g1"
                min="0"
                max="20"
                step="1"
                placeholder="Masukkan nilai G1"
                value="{{G1}}"
                required
            >

            <label>Nilai Periode Kedua (G2)</label>
            <input
                type="number"
                name="g2"
                min="0"
                max="20"
                step="1"
                placeholder="Masukkan nilai G2"
                value="{{G2}}"
                required
            >

            <label>Waktu Belajar (Studytime)</label>
            <select name="studytime" required>
                <option value="">Pilih waktu belajar</option>
                <option value="1" {{S1}}>Kurang dari 2 jam per minggu</option>
                <option value="2" {{S2}}>2–5 jam per minggu</option>
                <option value="3" {{S3}}>5–10 jam per minggu</option>
                <option value="4" {{S4}}>Lebih dari 10 jam per minggu</option>
            </select>

            <label>Jumlah Ketidakhadiran (Absences)</label>
            <input
                type="number"
                name="absences"
                min="0"
                max="75"
                step="1"
                placeholder="Masukkan jumlah ketidakhadiran"
                value="{{ABS}}"
                required
            >

            <button type="submit">PROSES ESTIMASI</button>

        </form>

        <div id="areaHasil" aria-live="polite">{{HASIL}}</div>

        <div class="catatan">
            <strong>Keterangan:</strong><br>
            G1 dan G2 merupakan nilai periode sebelumnya.
            Studytime merupakan kategori waktu belajar per minggu.
            Absences merupakan jumlah ketidakhadiran siswa.
            Hasil sistem merupakan estimasi berdasarkan aturan
            Fuzzy Mamdani yang dirancang.
        </div>

    </div>

    <script>
        const formEstimasi = document.getElementById("formEstimasi");
        const areaHasil = document.getElementById("areaHasil");
        const pilihanStudytime = formEstimasi.elements.studytime;
        const dataAwal = {{DATA_AWAL}};
        let grafikNilai = null;
        let sudahAdaHasil = false;
        let nomorPermintaan = 0;

        function hapusGrafik() {
            if (grafikNilai) {
                grafikNilai.destroy();
                grafikNilai = null;
            }
        }

        function tampilkanHasil(data) {
            hapusGrafik();
            areaHasil.innerHTML = `
                <div class="hasil">
                    <h2>Hasil Estimasi Prestasi</h2>
                    <p>Estimasi nilai akhir siswa:</p>
                    <div class="nilai">${data.nilai}</div>
                    <p>Kategori prestasi:
                    <strong>${data.kategori}</strong></p>
                </div>
                <div class="grafik">
                    <canvas id="grafikNilai" aria-label="Grafik perbandingan nilai akademik siswa"></canvas>
                </div>
            `;

            const nilaiGrafik = [data.g1, data.g2, data.nilai];
            const labelNilaiPlugin = {
                id: "labelNilai",
                afterDatasetsDraw(chart) {
                    const konteks = chart.ctx;
                    const batang = chart.getDatasetMeta(0).data;
                    konteks.save();
                    konteks.font = "bold 13px Arial";
                    konteks.fillStyle = "#1e293b";
                    konteks.textAlign = "center";
                    konteks.textBaseline = "bottom";
                    batang.forEach((elemen, indeks) => {
                        konteks.fillText(nilaiGrafik[indeks], elemen.x, elemen.y - 5);
                    });
                    konteks.restore();
                }
            };

            grafikNilai = new Chart(document.getElementById("grafikNilai"), {
                type: "bar",
                data: {
                    labels: ["G1", "G2", "Estimasi Nilai Akhir"],
                    datasets: [{
                        data: nilaiGrafik,
                        backgroundColor: ["#f59e0b", "#10b981", "#2563eb"],
                        borderColor: ["#d97706", "#059669", "#1d4ed8"],
                        borderWidth: 1
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { display: false },
                        title: {
                            display: true,
                            text: "Perbandingan Nilai Akademik Siswa"
                        }
                    },
                    scales: {
                        y: {
                            min: 0,
                            max: 20,
                            ticks: { stepSize: 2 },
                            title: { display: true, text: "Nilai" }
                        }
                    }
                },
                plugins: [labelNilaiPlugin]
            });
            sudahAdaHasil = true;
        }

        function tampilkanError(pesan) {
            hapusGrafik();
            areaHasil.innerHTML = '<div class="error" role="alert"></div>';
            areaHasil.querySelector(".error").textContent = pesan;
        }

        async function kirimEstimasi() {
            const nomorSaatIni = ++nomorPermintaan;

            try {
                const response = await fetch("/estimasi/", {
                    method: "POST",
                    body: new FormData(formEstimasi)
                });
                const data = await response.json();

                if (nomorSaatIni !== nomorPermintaan) {
                    return;
                }
                if (!response.ok) {
                    throw new Error(data.error || "Estimasi tidak dapat dihitung.");
                }

                tampilkanHasil(data);
            } catch (error) {
                if (nomorSaatIni === nomorPermintaan) {
                    tampilkanError(error.message || "Gagal menghubungi server.");
                }
            }
        }

        formEstimasi.addEventListener("submit", function(event) {
            event.preventDefault();
            kirimEstimasi();
        });

        pilihanStudytime.addEventListener("change", function() {
            if (sudahAdaHasil) {
                formEstimasi.requestSubmit();
            }
        });

        if (dataAwal) {
            tampilkanHasil(dataAwal);
        }
    </script>
</body>
</html>
"""


def validasi_input(data):
    g1 = float(data.get("g1", ""))
    g2 = float(data.get("g2", ""))
    studytime = int(data.get("studytime", ""))
    absences = int(data.get("absences", ""))

    if not (0 <= g1 <= 20 and 0 <= g2 <= 20):
        raise ValueError("Nilai G1 dan G2 harus antara 0 sampai 20.")

    if studytime not in [1, 2, 3, 4]:
        raise ValueError("Pilihan waktu belajar tidak valid.")

    if not (0 <= absences <= 75):
        raise ValueError("Jumlah ketidakhadiran harus antara 0 sampai 75.")

    return g1, g2, studytime, absences


def hitung_estimasi_json(request):
    if request.method != "POST":
        return JsonResponse(
            {"error": "Gunakan metode POST untuk menghitung estimasi."},
            status=405,
        )

    try:
        g1, g2, studytime, absences = validasi_input(request.POST)
    except (ValueError, TypeError) as error:
        return JsonResponse({"error": str(error)}, status=400)

    hasil = proses_fuzzy(g1, g2, studytime, absences)
    return JsonResponse({
        "g1": g1,
        "g2": g2,
        "nilai": hasil["nilai"],
        "kategori": hasil["kategori"],
    })


def tampilkan_halaman(request):
    hasil_html = ""
    g1_value = ""
    g2_value = ""
    abs_value = ""
    data_awal = None

    pilihan_studytime = {
        1: "",
        2: "",
        3: "",
        4: "",
    }

    if request.method == "POST":
        try:
            g1_value = request.POST.get("g1", "")
            g2_value = request.POST.get("g2", "")
            studytime_value = request.POST.get("studytime", "")
            abs_value = request.POST.get("absences", "")

            g1, g2, studytime, absences = validasi_input(request.POST)

            pilihan_studytime[studytime] = "selected"

            hasil = proses_fuzzy(g1, g2, studytime, absences)
            data_awal = {
                "g1": g1,
                "g2": g2,
                "nilai": hasil["nilai"],
                "kategori": hasil["kategori"],
            }

            hasil_html = f"""
                <div class="hasil">
                    <h2>Hasil Estimasi Prestasi</h2>
                    <p>Estimasi nilai akhir siswa:</p>
                    <div class="nilai">{hasil['nilai']}</div>
                    <p>Kategori prestasi:
                    <strong>{hasil['kategori']}</strong></p>
                </div>
            """

        except (ValueError, TypeError):
            hasil_html = """
                <div class="error">
                    Data tidak valid. Periksa kembali semua isian.
                </div>
            """

    halaman = HTML

    halaman = halaman.replace("{{G1}}", g1_value)
    halaman = halaman.replace("{{G2}}", g2_value)
    halaman = halaman.replace("{{ABS}}", abs_value)
    halaman = halaman.replace("{{DATA_AWAL}}", json.dumps(data_awal))

    for nomor in range(1, 5):
        halaman = halaman.replace(
            "{{S" + str(nomor) + "}}",
            pilihan_studytime[nomor],
        )

    halaman = halaman.replace("{{HASIL}}", hasil_html)

    return HttpResponse(halaman)


urlpatterns = [
    path("estimasi/", hitung_estimasi_json),
    path("", tampilkan_halaman),
]


# Vercel membutuhkan objek WSGI tingkat atas bernama `application`.
application = get_wsgi_application()


if __name__ == "__main__":
    from django.core.management import execute_from_command_line

    if len(sys.argv) == 1:
        sys.argv.extend([
            "runserver",
            "127.0.0.1:8000",
            "--noreload",
        ])

    execute_from_command_line(sys.argv)
