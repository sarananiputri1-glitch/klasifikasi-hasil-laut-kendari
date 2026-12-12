import os
import csv
import numpy as np
import pandas as pd

os.makedirs("data", exist_ok=True)

# Cari file data_asli_pps_kendari.csv di beberapa lokasi umum agar tidak FileNotFoundError
candidate_paths = [
    os.path.join("data", "data_asli_pps_kendari.csv"),
    os.path.join("Data", "data_asli_pps_kendari.csv"),
    "data_asli_pps_kendari.csv",
    os.path.join(os.path.expanduser("~"), "Downloads", "data_asli_pps_kendari.csv"),
]

raw_path = None
for p in candidate_paths:
    if os.path.exists(p):
        raw_path = p
        break

if raw_path is None:
    raise FileNotFoundError(
        "File 'data_asli_pps_kendari.csv' belum ditemukan! "
        "Salin file tersebut dari folder Downloads ke dalam folder 'Data' di proyek ini."
    )

with open(raw_path, "r", encoding="utf-8", errors="replace") as f:
    reader = list(csv.reader(f))

# 1. Ekstrak Tabel Kondisi Ikan PPS Kendari (Segar / Beku / Olahan)
kondisi_map = {}
for r in reader:
    if len(r) == 4 and r[0].strip() != "Nama Jenis Ikan":
        val3 = r[2].strip()
        if val3 in ("Segar", "Beku", "Olahan"):
            nama = r[0].strip().lower()
            qty = float(r[3].replace(".", "").replace(",", "."))
            if nama not in kondisi_map or qty > kondisi_map[nama][1]:
                kondisi_map[nama] = (val3, qty)

# 2. Ekstrak Tabel Produksi (Kg) dan Harga Rata-Rata (Rp./Kg) PPS Kendari
rows = []
for r in reader:
    if len(r) == 4 and r[0].strip() != "Nama Jenis Ikan":
        val3 = r[2].strip()
        if val3 not in ("Segar", "Beku", "Olahan"):
            try:
                prod_kg = float(val3.replace(".", "").replace(",", "."))
                harga_rp = float(r[3].replace(".", "").replace(",", "."))
                nama = r[0].strip()
                latin = r[1].strip()
                nilai_rp = prod_kg * harga_rp
                kondisi_pps, qty_kondisi = kondisi_map.get(nama.lower(), ("Segar", prod_kg))
                rows.append({
                    "Nama_Jenis_Ikan": nama,
                    "Nama_Latin": latin,
                    "Produksi_Kg": prod_kg,
                    "Harga_Rp_Kg": harga_rp,
                    "Nilai_Produksi_Rp": nilai_rp,
                    "Kondisi_Dominan_PPS": kondisi_pps,
                    "Volume_Kondisi_Kg": qty_kondisi
                })
            except ValueError:
                continue

df = pd.DataFrame(rows)

# Feature Engineering berbasis data asli PPS Kendari
df["Log_Produksi"] = np.log1p(df["Produksi_Kg"])
df["Log_Nilai_Produksi"] = np.log1p(df["Nilai_Produksi_Rp"])
df["Rasio_Harga_Terhadap_Median"] = df["Harga_Rp_Kg"] / df["Harga_Rp_Kg"].median()
df["Skor_Prioritas_Ekonomi"] = (df["Log_Produksi"] * 0.6) + (df["Rasio_Harga_Terhadap_Median"] * 4.0)
df["Kode_Kondisi_PPS"] = df["Kondisi_Dominan_PPS"].map({"Segar": 0, "Beku": 1, "Olahan": 2}).fillna(0).astype(int)

# Target Klasifikasi 3 Kelas Komoditas & Skala Pendaratan Hasil Laut PPS Kendari
df["Kelas_Komoditas"] = pd.qcut(df["Skor_Prioritas_Ekonomi"], q=3, labels=[0, 1, 2]).astype(int)

out_clean = os.path.join("data", "pps_kendari_clean.csv")
df.to_csv(out_clean, index=False)

print(f"[SUKSES] Preprocessing data asli PPS Kendari selesai -> {out_clean}")
print(f"Sumber file dibaca dari: {raw_path}")
print(f"Total komoditas valid: {len(df)} baris, {df.shape[1]} kolom")
print("Distribusi Kelas Komoditas:", df["Kelas_Komoditas"].value_counts().sort_index().to_dict())