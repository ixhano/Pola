# CNN vs Swin-Tiny + SVM — Colab

Repositori eksperimen mini project Pengenalan Pola: membandingkan **EfficientNet-B0 frozen** (CNN) dan **Swin Transformer Tiny frozen** (Transformer) sebagai feature extractor, dengan pipeline SVM RBF yang sama, pada dataset Liquid-Based Cytology (LBC) empat kelas.

## Berkas

| Berkas | Status | Keterangan |
|---|---|---|
| `CNN_Swin_SVM_LBC_Experiment.ipynb` | **v1 — dipertahankan sebagai rekaman** | Sudah pernah dijalankan; output eksekusinya tersimpan di dalam berkas. **Jangan dijalankan ulang** agar rekaman tidak tertimpa. Hasil test-nya tidak dapat dipakai (lihat catatan di bawah). |
| `CNN_Swin_SVM_LBC_Experiment_v2.ipynb` | **v2 — dipakai untuk hasil** | Memperbaiki unit pengelompokan split. Menjalankan tiga protokol (image-level, slide-group, slide-group CV) secara berdampingan. Belum dijalankan. |

## Peta sel

Setiap sel kode diawali komentar `# [LANGKAH x] ...` sehingga bisa dicari dengan `Ctrl+F` di Colab. Jalankan berurutan.

| Label | Isi | Perkiraan waktu |
|---|---|---|
| `[LANGKAH 0]` | Mount Drive, import, seed | detik |
| `[LANGKAH 1]` | Lokasi dataset dan folder output | detik |
| `[LANGKAH 2]` | Audit 962 citra, SHA-256, turunkan `slide_id` | ~1 menit |
| `[LANGKAH 3a]` | Definisi pembentuk manifest split (P1/P2/P3) | detik |
| `[LANGKAH 3b]` | Rekap ukuran split semua seed dan lipatan | detik |
| `[LANGKAH 4]` | Ekstraksi fitur beku EfficientNet-B0 & Swin-T | 5–15 menit (cache: detik) |
| `[LANGKAH 5a]` | Metrik, pipeline SVM, tuning GridSearchCV | beberapa menit |
| `[LANGKAH 5b]` | Evaluasi berulang semua protokol | beberapa menit |
| `[LANGKAH 6a]` | Metrik per kelas dan confusion matrix | detik |
| **`[LANGKAH 6b]`** | **Bootstrap per slide** — sel yang diperbaiki di commit `05bf267` | ~1 menit |
| **`[LANGKAH 7]`** | **Simpan artefak dan `run_summary.json`** | detik |
| **`[LANGKAH 8]`** | **Uji signifikansi: 20 seed tambahan (P1, P2) + Wilcoxon** | 1–3 menit |

> `[LANGKAH 8]` opsional tetapi disarankan: dengan 5 seed, uji Wilcoxon dua sisi tidak dapat mencapai p < 0,05 (p minimum eksak 0,0625). Dengan 20 seed, batas itu turun ke 2 × 10⁻⁶ sehingga uji menjadi mungkin.

> Bila runtime sudah mati, cukup `Runtime → Run all`. Fitur tersimpan di `feature_cache/`, jadi `[LANGKAH 4]` tidak mengulang ekstraksi.

## Cara menjalankan v2

Buka `CNN_Swin_SVM_LBC_Experiment_v2.ipynb` di Google Colab, aktifkan GPU (opsional — fitur di-cache sehingga penggantian split tidak perlu ekstraksi ulang), lalu jalankan berurutan.

Notebook mencari kelas `NILM`, `LSIL`, `HSIL`, `SCC` di `/content/drive/MyDrive/dataset_cervical` atau `/content/drive/MyDrive/dataset_lbc`. Sesuaikan `DATA_ROOT` jika perlu.

Output, cache, manifest, dan model disimpan ke `MyDrive/LBC_CNN_Swin_SVM_Results_v2`, terpisah dari hasil v1 di `MyDrive/LBC_CNN_Swin_SVM_Results`.

## Penting: koreksi klaim pada v1

Versi 1 memakai `sha256` sebagai `groups` pada `StratifiedGroupKFold`. Dataset ini memiliki **962 SHA-256 unik dan 0 duplikat identik**, sehingga `groups` bernilai unik per citra dan `StratifiedGroupKFold` berperilaku seperti `StratifiedKFold` biasa. Pernyataan pada dokumentasi v1 bahwa "duplikat identik dijaga agar tidak melintasi split" karena itu benar secara teknis tetapi **tidak relevan** — tidak ada duplikat yang perlu dijaga.

Unit dependensi yang sebenarnya adalah **slide**: dataset ini berisi **61 slide** (NILM 43, LSIL 4, HSIL 10, SCC 4), diturunkan dari pola nama berkas. Citra dalam satu slide berbagi kondisi akuisisi (pewarnaan, pencahayaan, kepadatan sel), sehingga pembagian tingkat citra membocorkan informasi slide ke data uji.

Konsekuensinya, hasil test v1 (EfficientNet-B0 Macro-F1 0,8566; Swin-T 1,0000) **tidak dapat dipakai sebagai temuan**. Rincian lengkap ada di `../Audit Hasil dan Arah Jurnal.md`.

## Protokol v2

| Kode | Split | Tujuan |
|---|---|---|
| **P1** | image-level 70/15/15, 5 seed | mereproduksi praktik literatur |
| **P2** | slide-group 70/15/15, 5 seed, min 1 slide/kelas di val & test | mengendalikan dependensi slide |
| **P3** | slide-group 4-fold CV, semua slide terpakai | estimasi paling stabil; LSIL/SCC = leave-one-slide-out |

Setiap protokol dijalankan dengan dua konfigurasi classifier: `tuned` (hasil GridSearchCV) dan `fixed` (C=1, gamma=scale, balanced untuk kedua backbone) sebagai kontrol netral.

## Batasan

Tidak ada ID pasien terverifikasi; `slide_id` berasal dari nama berkas. Hanya 61 slide, dengan LSIL dan SCC masing-masing 4 slide. Satu dataset publik, tanpa validasi eksternal. Hasil **bukan** patient-level.

Lihat `../Riset Awal CNN Swin SVM.md` untuk status gap dan `../Audit Hasil dan Arah Jurnal.md` untuk audit lengkap.
