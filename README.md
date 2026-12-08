# CNN vs Swin-Tiny + SVM — Colab

Repositori eksperimen mini project Pengenalan Pola: membandingkan **EfficientNet-B0 frozen** (CNN) dan **Swin Transformer Tiny frozen** (Transformer) sebagai feature extractor, dengan pipeline SVM RBF yang sama, pada dataset Liquid-Based Cytology (LBC) empat kelas.

## Berkas

| Berkas | Keterangan |
|---|---|
| `CNN_Swin_SVM_LBC_Experiment.ipynb` | Notebook eksperimen utama. Sudah dijalankan; output eksekusi tersimpan di dalam berkas. |
| `Skenario Percobaan.xlsx` | Rancangan percobaan, 32 kombinasi hiperparameter, hasil tuning, evaluasi berulang, dan uji signifikansi. |
| `template-jepin.docx` | Template naskah JEPIN (dua kolom A4). |
| `manuscript/` | Naskah dan gambar. |
| `results_v2/` | Artefak signifikansi (CSV/JSON) hasil eksekusi. |

## Peta sel

Setiap sel kode diawali komentar `# [CELL x] ...` sehingga bisa dicari dengan `Ctrl+F` di Colab. Jalankan berurutan.

| Label | Isi | Perkiraan waktu |
|---|---|---|
| `[CELL 0]` | Mount Drive, import, seed | detik |
| `[CELL 1]` | Lokasi dataset dan folder output | detik |
| `[CELL 2]` | Audit 962 citra, SHA-256, turunkan `slide_id` | ~1 menit |
| `[CELL 3a]` | Definisi pembentuk manifest split (P1/P2/P3) | detik |
| `[CELL 3b]` | Rekap ukuran split semua seed dan lipatan | detik |
| `[CELL 4]` | Ekstraksi fitur beku EfficientNet-B0 & Swin-T | 5–15 menit (cache: detik) |
| `[CELL 5a]` | Metrik, pipeline SVM, tuning GridSearchCV | beberapa menit |
| `[CELL 5b]` | Evaluasi berulang semua protokol | beberapa menit |
| `[CELL 6a]` | Metrik per kelas dan confusion matrix | detik |
| `[CELL 6b]` | Bootstrap per slide | ~1 menit |
| `[CELL 7]` | Simpan artefak dan `run_summary.json` | detik |
| `[CELL 8]` | Uji signifikansi: 20 seed tambahan (P1, P2) + Wilcoxon | 1–3 menit |

> `[CELL 8]` diperlukan untuk uji formal: dengan 5 seed, uji Wilcoxon dua sisi tidak dapat mencapai p < 0,05 (p minimum eksak 0,0625). Dengan 20 seed, batas itu turun ke 2 × 10⁻⁶ sehingga uji menjadi mungkin.

> Bila runtime sudah mati, cukup `Runtime → Run all`. Fitur tersimpan di `feature_cache/`, jadi `[CELL 4]` tidak mengulang ekstraksi.

## Cara menjalankan

Buka `CNN_Swin_SVM_LBC_Experiment.ipynb` di Google Colab, aktifkan GPU (opsional — fitur di-cache sehingga penggantian split tidak perlu ekstraksi ulang), lalu jalankan berurutan.

Notebook mencari kelas `NILM`, `LSIL`, `HSIL`, `SCC` di `/content/drive/MyDrive/dataset_cervical` atau `/content/drive/MyDrive/dataset_lbc`. Sesuaikan `DATA_ROOT` jika perlu.

Output, cache, manifest, dan model disimpan ke `MyDrive/LBC_CNN_Swin_SVM_Results_v2`.

## Unit pengelompokan: slide, bukan hash

Pemeriksaan SHA-256 menemukan **962 hash unik dan 0 duplikat identik** pada dataset ini. Konsekuensinya, hash tidak dapat dipakai sebagai kunci grup: setiap citra akan menjadi grup sendiri dan pembagian yang dijalankan tetap bersifat tingkat citra. Pernyataan bahwa "duplikat identik dijaga agar tidak melintasi split" benar secara teknis tetapi tidak relevan, karena tidak ada duplikat yang perlu dijaga.

Unit dependensi yang sebenarnya adalah **slide**: dataset ini berisi **61 slide** (NILM 43, LSIL 4, HSIL 10, SCC 4), diturunkan dari pola nama berkas. Citra dalam satu slide berbagi kondisi akuisisi (pewarnaan, pencahayaan, kepadatan sel), sehingga pembagian tingkat citra membocorkan informasi slide ke data uji. Rincian lengkap ada di `../Audit Hasil dan Arah Jurnal.md`.

## Protokol

| Kode | Split | Tujuan |
|---|---|---|
| **P1** | image-level 70/15/15, 5 seed | mereproduksi praktik literatur |
| **P2** | slide-group 70/15/15, 5 seed, min 1 slide/kelas di val & test | mengendalikan dependensi slide |
| **P3** | slide-group 4-fold CV, semua slide terpakai | estimasi paling stabil; LSIL/SCC = leave-one-slide-out |

Setiap protokol dijalankan dengan dua konfigurasi classifier: `tuned` (hasil GridSearchCV) dan `fixed` (C=1, gamma=scale, balanced untuk kedua backbone) sebagai kontrol netral.

## Batasan

Tidak ada ID pasien terverifikasi; `slide_id` berasal dari nama berkas. Hanya 61 slide, dengan LSIL dan SCC masing-masing 4 slide. Satu dataset publik, tanpa validasi eksternal. Hasil **bukan** patient-level.

Lihat `../Riset Awal CNN Swin SVM.md` untuk status gap dan `../Audit Hasil dan Arah Jurnal.md` untuk audit lengkap.
