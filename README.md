# Klasifikasi Jenis dan Kesegaran Hasil Laut di Kota Kendari dengan Extra Trees dan Forward Chaining Certainty Factor untuk Rekomendasi Pascapanen

Proyek Final (UAS) Mata Kuliah **Kecerdasan Buatan (EEA63032)** — Jurusan Teknik Informatika, Fakultas Teknik, Universitas Halu Oleo.

## Sumber Data
Dataset asli pendaratan komoditas perikanan diperoleh langsung dari portal resmi **Pusat Informasi Pelabuhan Perikanan (PIPP) Kementerian Kelautan dan Perikanan (KKP) — Pelabuhan Perikanan Samudera (PPS) Kendari** (`pipp.kkp.go.id`), mencakup 39 komoditas hasil laut beserta volume produksi (Kg), harga rata-rata produsen (Rp/Kg), dan kondisi ikan tercatat (Segar/Beku/Olahan).

## Arsitektur Sistem Hybrid AI
1. **Machine Learning (`Extra Trees Classifier`)**: Mengklasifikasikan kategori skala dan nilai ekonomi komoditas hasil laut PPS Kendari, dibandingkan dengan *Random Forest* dan *MLP Neural Network* menggunakan validasi silang *5-Fold Cross-Validation* serta *80:20 Train-Test Split*.
2. **Sistem Pakar AI Klasik (`Forward Chaining` & `Certainty Factor`)**: Mengevaluasi tingkat kesegaran organoleptik dan suhu produk berdasarkan baku mutu **SNI 2729:2013** melalui 10 aturan *IF–THEN* untuk menghasilkan rekomendasi penanganan pascapanen beserta tingkat keyakinannya.
