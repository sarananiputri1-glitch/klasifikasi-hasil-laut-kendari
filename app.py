import os
import importlib.util
import streamlit as st
import pandas as pd
import numpy as np
import joblib
import plotly.express as px

spec = importlib.util.spec_from_file_location("expert_rules", "03_expert_rules.py")
expert_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(expert_module)

run_forward_chaining = expert_module.run_forward_chaining
RULES = expert_module.RULES

st.set_page_config(
    page_title="Klasifikasi Hasil Laut Kendari - Extra Trees & Forward Chaining",
    page_icon="🐟",
    layout="wide"
)

@st.cache_resource
def load_assets():
    bundle = joblib.load(os.path.join("model", "hasil_laut_kendari_bundle.joblib"))
    clean_path = os.path.join("data", "pps_kendari_clean.csv")
    if not os.path.exists(clean_path):
        clean_path = os.path.join("Data", "pps_kendari_clean.csv")
    df = pd.read_csv(clean_path)
    return bundle, df

bundle, df = load_assets()
models = bundle["models"]
feature_names = bundle["feature_names"]
class_labels = bundle["class_labels"]

st.title("🐟 Sistem Klasifikasi Jenis & Kesegaran Hasil Laut Kota Kendari")
st.markdown(
    "Integrasi **Extra Trees Classifier** (berbasis data asli pendaratan **PPS Kendari / PIPP KKP**) dan "
    "**Sistem Pakar Forward Chaining + Certainty Factor (SNI 2729:2013)** untuk rekomendasi penanganan pascapanen."
)

st.sidebar.header("⚙️ Panel Kontrol Model & Data")
selected_model_name = st.sidebar.selectbox(
    "Pilih Algoritma Machine Learning:",
    list(models.keys()),
    index=0
)
active_model = models[selected_model_name]

st.sidebar.markdown("---")
st.sidebar.subheader("🐠 Pilih Sampel Komoditas Asli PPS Kendari")
jenis_list = ["Input Manual"] + [
    f"{row['Nama_Jenis_Ikan']} ({row['Nama_Latin']}) - {row['Produksi_Kg']:,.0f} Kg"
    for _, row in df.iterrows()
]
selected_sample = st.sidebar.selectbox("Ambil data pendaratan nyata:", jenis_list, index=1)

if selected_sample != "Input Manual":
    idx_sample = jenis_list.index(selected_sample) - 1
    row_sel = df.iloc[idx_sample]
    def_nama = str(row_sel["Nama_Jenis_Ikan"])
    def_prod = float(row_sel["Produksi_Kg"])
    def_harga = float(row_sel["Harga_Rp_Kg"])
    def_kondisi = str(row_sel["Kondisi_Dominan_PPS"])
else:
    def_nama = "Cakalang"
    def_prod = 5000.0
    def_harga = 18000.0
    def_kondisi = "Segar"

tab1, tab2, tab3, tab4 = st.tabs([
    "🔍 Diagnosis Komoditas & Pascapanen",
    "📊 Evaluasi Extra Trees vs Pembanding",
    "🧠 Basis Pengetahuan (10 Aturan CF)",
    "📋 Data Asli PPS Kendari (PIPP KKP)"
])

with tab1:
    st.subheader("1. Data Komoditas Pendaratan (PPS Kendari) & Parameter Kesegaran (SNI 2729:2013)")
    c1, c2 = st.columns(2)

    with c1:
        st.markdown("**A. Fitur Data Pendaratan PPS Kendari (Input Machine Learning)**")
        nama_ikan = st.text_input("Nama Jenis Hasil Laut", value=def_nama)
        produksi_kg = st.number_input("Volume Produksi Pendaratan (Kg)", min_value=1.0, max_value=2000000.0, value=def_prod, step=100.0)
        harga_rp = st.number_input("Harga Rata-Rata Produsen (Rp/Kg)", min_value=1000.0, max_value=200000.0, value=def_harga, step=500.0)
        kondisi_pps = st.selectbox("Kondisi Dominan Tercatat di Pelabuhan", ["Segar", "Beku", "Olahan"], index=["Segar", "Beku", "Olahan"].index(def_kondisi))

    with c2:
        st.markdown("**B. Pemeriksaan Organoleptik & Suhu (Input Sistem Pakar SNI)**")
        suhu = st.slider("Suhu Inti Produk Hasil Laut (°C)", 0.0, 25.0, 2.5, 0.5)
        mata = st.slider("Skor Kecerahan Mata (1 = Keruh/Cekung, 9 = Cerah/Cembung)", 1.0, 9.0, 8.0, 0.5)
        insang = st.slider("Skor Warna Insang/Mantel (1 = Cokelat/Lendir, 9 = Merah Cemerlang)", 1.0, 9.0, 8.0, 0.5)
        tekstur = st.slider("Skor Tekstur Daging (1 = Lunak/Bekas Jari, 9 = Padat/Elastis)", 1.0, 9.0, 8.0, 0.5)
        aroma = st.slider("Skor Aroma / Bau (1 = Busuk/Amoniak, 9 = Segar Spesifik Jenis)", 1.0, 9.0, 8.5, 0.5)

    nilai_prod = produksi_kg * harga_rp
    log_prod = np.log1p(produksi_kg)
    rasio_harga = harga_rp / df["Harga_Rp_Kg"].median()
    kode_kondisi = {"Segar": 0, "Beku": 1, "Olahan": 2}[kondisi_pps]

    X_input = pd.DataFrame([{
        "Produksi_Kg": produksi_kg,
        "Harga_Rp_Kg": harga_rp,
        "Nilai_Produksi_Rp": nilai_prod,
        "Log_Produksi": log_prod,
        "Rasio_Harga_Terhadap_Median": rasio_harga,
        "Kode_Kondisi_PPS": kode_kondisi
    }])[feature_names]

    if st.button("🚀 Jalankan Klasifikasi Extra Trees & Rekomendasi Pascapanen", type="primary", use_container_width=True):
        pred_class = int(active_model.predict(X_input)[0])
        probs = active_model.predict_proba(X_input)[0]
        pred_prob = float(np.max(probs))

        fakta_pakar = {
            "kondisi_pps": kondisi_pps,
            "suhu": suhu,
            "mata": mata,
            "insang": insang,
            "tekstur": tekstur,
            "aroma": aroma
        }
        hasil_pakar = run_forward_chaining(fakta_pakar, pred_class, pred_prob)

        st.markdown("---")
        col_res1, col_res2 = st.columns([1, 1.35])

        with col_res1:
            st.subheader("🤖 Hasil Klasifikasi Machine Learning")
            st.info(f"**Komoditas:** {nama_ikan} | **Kategori:** {class_labels[pred_class]}")
            st.metric("Keyakinan Model (Probabilitas)", f"{pred_prob * 100:.2f}%", delta=selected_model_name)

            prob_df = pd.DataFrame({
                "Kategori": ["Skala Lokal (0)", "Unggulan Menengah (1)", "Industri/Ekspor (2)"],
                "Probabilitas (%)": [probs[0] * 100, probs[1] * 100, probs[2] * 100]
            })
            fig_prob = px.bar(
                prob_df, x="Kategori", y="Probabilitas (%)", color="Kategori",
                color_discrete_sequence=["#3498db", "#f39c12", "#2ecc71"],
                range_y=[0, 105]
            )
            fig_prob.update_layout(height=260, showlegend=False, margin=dict(t=10, b=10))
            st.plotly_chart(fig_prob, use_container_width=True)

        with col_res2:
            st.subheader("🧩 Rekomendasi Pascapanen (Forward Chaining & CF)")
            st.success(
                f"**Status Kesegaran:** {hasil_pakar['status_kesegaran']} "
                f"(Skor Rata-rata Organoleptik: **{hasil_pakar['skor_rata']} / 9.0** | "
                f"CF Gabungan: **{hasil_pakar['total_cf'] * 100:.2f}%**)"
            )
            if hasil_pakar["fired_rules"]:
                st.dataframe(pd.DataFrame(hasil_pakar["fired_rules"]), use_container_width=True, hide_index=True)
            else:
                st.warning("Tidak ada aturan spesifik yang terpicu untuk kombinasi parameter ini.")

with tab2:
    st.subheader("Perbandingan Performa Extra Trees vs Model Pembanding (5-Fold CV & Data Uji 20%)")
    metrics_df = pd.DataFrame(bundle["metrics_summary"])
    st.dataframe(metrics_df, use_container_width=True, hide_index=True)

    fig_cmp = px.bar(
        metrics_df.melt(id_vars="Algoritma", value_vars=["CV_Mean", "Test_Accuracy", "Precision", "Recall", "F1_Score"]),
        x="Algoritma", y="value", color="variable", barmode="group",
        labels={"value": "Skor Metrik", "variable": "Metrik Evaluasi"},
        range_y=[0.0, 1.05]
    )
    fig_cmp.update_layout(height=360)
    st.plotly_chart(fig_cmp, use_container_width=True)

    st.subheader("Feature Importance (Extra Trees Classifier)")
    et_model = models["Extra Trees (Model Utama)"]
    imp_df = pd.DataFrame({
        "Fitur": feature_names,
        "Importance": et_model.feature_importances_
    }).sort_values("Importance", ascending=True)
    fig_imp = px.bar(imp_df, x="Importance", y="Fitur", orientation="h", color="Importance", color_continuous_scale="Teal")
    fig_imp.update_layout(height=340)
    st.plotly_chart(fig_imp, use_container_width=True)

with tab3:
    st.subheader("Basis Pengetahuan Sistem Pakar Pascapanen (10 Aturan IF–THEN)")
    rule_df = pd.DataFrame([
        {
            "Kode": r["id"],
            "Diagnosis Pascapanen": r["nama"],
            "Aturan (IF)": r["kondisi_teks"],
            "Prioritas": r["prioritas"],
            "CF Pakar": r["cf_pakar"],
            "Rekomendasi Tindakan (THEN)": r["aksi"]
        }
        for r in RULES
    ])
    st.dataframe(rule_df, use_container_width=True, hide_index=True)

with tab4:
    st.subheader("Dataset Asli Pendaratan Hasil Laut PPS Kendari (PIPP KKP)")
    c1, c2, c3 = st.columns(3)
    c1.metric("Jumlah Komoditas Tercatat", f"{len(df)} Jenis")
    c2.metric("Total Volume Pendaratan", f"{df['Produksi_Kg'].sum():,.1f} Kg")
    c3.metric("Rata-Rata Harga Produsen", f"Rp {df['Harga_Rp_Kg'].mean():,.0f} / Kg")

    fig_top = px.bar(
        df.sort_values("Produksi_Kg", ascending=False).head(12),
        x="Nama_Jenis_Ikan", y="Produksi_Kg", color="Harga_Rp_Kg",
        title="12 Komoditas dengan Volume Pendaratan Terbesar di PPS Kendari (Kg)",
        labels={"Produksi_Kg": "Produksi (Kg)", "Nama_Jenis_Ikan": "Jenis Ikan", "Harga_Rp_Kg": "Harga (Rp/Kg)"}
    )
    st.plotly_chart(fig_top, use_container_width=True)
    st.dataframe(df, use_container_width=True)