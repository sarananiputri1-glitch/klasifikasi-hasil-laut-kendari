# Sistem Pakar AI Klasik: 10 Aturan IF-THEN, Forward Chaining & Certainty Factor (CF)
# Domain: Penilaian Tingkat Kesegaran & Rekomendasi Pascapanen Hasil Laut Kota Kendari (SNI 2729:2013)

RULES = [
    {
        "id": "R01",
        "nama": "Mutu Ekspor Prima (Cold Chain ABF)",
        "kondisi_teks": "Kelas Komoditas == 2 (Industri/Ekspor) AND Skor Organoleptik >= 8.0 AND Suhu <= 3.0°C",
        "prioritas": "Sangat Tinggi (Ekspor)",
        "cf_pakar": 0.95,
        "aksi": "Pertahankan rantai dingin; lakukan pembekuan cepat Air Blast Freezer (ABF) suhu -35°C dan simpan di Cold Storage -20°C untuk ekspor/industri.",
        "cek": lambda f: f["kelas_komoditas"] == 2 and f["skor_rata"] >= 8.0 and f["suhu"] <= 3.0
    },
    {
        "id": "R02",
        "nama": "Komoditas Premium Segar (Distribusi Dingin)",
        "kondisi_teks": "Kelas Komoditas == 1 (Unggulan) AND Skor Organoleptik >= 7.5 AND Suhu <= 4.0°C",
        "prioritas": "Tinggi (Segar Prima)",
        "cf_pakar": 0.90,
        "aksi": "Kemas menggunakan box berinsulasi dengan rasio es curah : ikan = 1 : 1 untuk distribusi restoran, hotel, dan pasar modern Kota Kendari.",
        "cek": lambda f: f["kelas_komoditas"] == 1 and f["skor_rata"] >= 7.5 and f["suhu"] <= 4.0
    },
    {
        "id": "R03",
        "nama": "Segar Layak Konsumsi Lokal (Es Curah)",
        "kondisi_teks": "Skor Organoleptik >= 7.0 AND Suhu <= 5.0°C",
        "prioritas": "Normal (Segar)",
        "cf_pakar": 0.85,
        "aksi": "Layak dipasarkan langsung di TPI / Pasar Sentral Kendari dengan penambahan es curah secara berkala menjaga suhu < 4°C.",
        "cek": lambda f: f["skor_rata"] >= 7.0 and f["suhu"] <= 5.0
    },
    {
        "id": "R04",
        "nama": "Peringatan Suhu Rantai Dingin Meningkat",
        "kondisi_teks": "Skor Organoleptik >= 6.5 AND Suhu > 5.0°C",
        "prioritas": "Waspada (Koreksi Suhu)",
        "cf_pakar": 0.88,
        "aksi": "Segera lakukan pre-cooling (pencucian air dingin bersuhu 0-2°C) dan tambah lapisan es hancur untuk menghambat pertumbuhan bakteri.",
        "cek": lambda f: f["skor_rata"] >= 6.5 and f["suhu"] > 5.0
    },
    {
        "id": "R05",
        "nama": "Kemunduran Mutu Awal pada Mata & Insang",
        "kondisi_teks": "5.5 <= Skor Organoleptik < 7.0 AND (Skor Mata < 6.5 OR Skor Insang < 6.5)",
        "prioritas": "Sedang (Prioritas Jual Cepat)",
        "cf_pakar": 0.86,
        "aksi": "Prioritaskan penjualan segera di pasar lokal dalam waktu < 6 jam atau lakukan penyiangan (buang insang & isi perut) sebelum pendinginan.",
        "cek": lambda f: (5.5 <= f["skor_rata"] < 7.0) and (f["mata"] < 6.5 or f["insang"] < 6.5)
    },
    {
        "id": "R06",
        "nama": "Rekomendasi Pengolahan Ikan Asap / Pindang",
        "kondisi_teks": "5.0 <= Skor Organoleptik < 6.5 AND Kelas Komoditas in [1, 2]",
        "prioritas": "Sedang (Diversifikasi Olahan)",
        "cf_pakar": 0.84,
        "aksi": "Alihkan ke unit pengolahan pascapanen (ikan asap/cakalang fufu, pemindangan, atau penggaraman) guna memperpanjang daya simpan.",
        "cek": lambda f: (5.0 <= f["skor_rata"] < 6.5) and (f["kelas_komoditas"] in [1, 2])
    },
    {
        "id": "R07",
        "nama": "Rekomendasi Pengolahan Abon / Bakso Ikan",
        "kondisi_teks": "5.0 <= Skor Organoleptik < 6.5 AND Tekstur >= 5.5",
        "prioritas": "Sedang (Olahan Surimi/Abon)",
        "cf_pakar": 0.80,
        "aksi": "Olahlah menjadi produk bernilai tambah seperti abon ikan, bakso ikan, atau kerupuk ikan sebelum terjadi penurunan tekstur lebih lanjut.",
        "cek": lambda f: (5.0 <= f["skor_rata"] < 6.5) and (f["tekstur"] >= 5.5)
    },
    {
        "id": "R08",
        "nama": "Penurunan Tekstur Daging & Aroma Amoniak Awal",
        "kondisi_teks": "Tekstur < 5.5 AND Aroma < 5.5",
        "prioritas": "Tinggi (Kontrol Mutu)",
        "cf_pakar": 0.91,
        "aksi": "Pisahkan dari kelompok ikan segar (karantina batch) untuk mencegah kontaminasi silang mikroba pembusuk.",
        "cek": lambda f: f["tekstur"] < 5.5 and f["aroma"] < 5.5
    },
    {
        "id": "R09",
        "nama": "Produk Olahan / Beku PPS Kendari",
        "kondisi_teks": "Kondisi PPS in ['Beku', 'Olahan'] AND Skor Organoleptik >= 6.0",
        "prioritas": "Normal (Gudang Beku)",
        "cf_pakar": 0.87,
        "aksi": "Pertahankan penyimpanan pada suhu beku stabil (-18°C s.d. -20°C) dan hindari fluktuasi suhu (thawing berulang) saat distribusi.",
        "cek": lambda f: (f["kondisi_pps"] in ["Beku", "Olahan"]) and (f["skor_rata"] >= 6.0)
    },
    {
        "id": "R10",
        "nama": "Tidak Layak Konsumsi Segar (Afkir / Tepung Ikan)",
        "kondisi_teks": "Skor Organoleptik < 5.0 OR Aroma <= 4.0",
        "prioritas": "Kritis (Afkir / Non-Konsumsi)",
        "cf_pakar": 0.96,
        "aksi": "TOLAK untuk konsumsi manusia; alihkan sebagai bahan baku tepung ikan (pakan ternak/akuakultur) sesuai standar keamanan pangan SNI.",
        "cek": lambda f: f["skor_rata"] < 5.0 or f["aroma"] <= 4.0
    }
]


def combine_cf(cf1, cf2):
    return cf1 + cf2 * (1.0 - cf1)


def run_forward_chaining(fakta_input, kelas_komoditas, prob_ml):
    skor_rata = (
        fakta_input["mata"]
        + fakta_input["insang"]
        + fakta_input["tekstur"]
        + fakta_input["aroma"]
    ) / 4.0

    fakta = {
        "kelas_komoditas": kelas_komoditas,
        "kondisi_pps": fakta_input["kondisi_pps"],
        "suhu": fakta_input["suhu"],
        "mata": fakta_input["mata"],
        "insang": fakta_input["insang"],
        "tekstur": fakta_input["tekstur"],
        "aroma": fakta_input["aroma"],
        "skor_rata": skor_rata
    }

    fired_rules = []
    combined_cf = 0.0

    for rule in RULES:
        if rule["cek"](fakta):
            cf_evidence = round(rule["cf_pakar"] * prob_ml, 4)
            combined_cf = combine_cf(combined_cf, cf_evidence)
            fired_rules.append({
                "Kode": rule["id"],
                "Diagnosis Pascapanen": rule["nama"],
                "Prioritas": rule["prioritas"],
                "CF Gabungan": f"{cf_evidence * 100:.2f}%",
                "Rekomendasi Tindakan": rule["aksi"]
            })

    if skor_rata >= 7.0 and fakta_input["suhu"] <= 5.0:
        status_kesegaran = "SANGAT SEGAR / PRIMA (Memenuhi SNI 2729:2013 >= 7)"
    elif skor_rata >= 5.0:
        status_kesegaran = "SEGAR MENURUN / PERLU PENANGANAN CEPAT"
    else:
        status_kesegaran = "KURANG SEGAR / TIDAK LAYAK KONSUMSI SEGAR (SNI < 5)"

    return {
        "skor_rata": round(skor_rata, 2),
        "status_kesegaran": status_kesegaran,
        "fired_rules": fired_rules,
        "total_cf": round(combined_cf, 4)
    }