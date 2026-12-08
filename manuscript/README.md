# Manuskrip JEPIN

Draft naskah untuk mini project Pengenalan Pola, disusun langsung di atas `../template-jepin.docx`.

## Berkas

| Berkas | Keterangan |
|---|---|
| `Manuskrip JEPIN - CNN vs Swin LBC.docx` | draft naskah, mengikuti template JEPIN (A4, dua kolom, gaya IEEE) |
| `figures/fig1_macro_f1_protokol.png` | Gambar 1 — Macro-F1 uji pada tiga protokol |
| `figures/fig2_selisih_ci.png` | Gambar 2 — selisih Macro-F1 dengan IK95 bootstrap per slide |
| `figures/make_figs.py` | skrip pembuat kedua gambar (data ditulis manual dari hasil Colab) |

## Isi naskah

- Judul: *Pengaruh Unit Pengelompokan Data terhadap Perbandingan EfficientNet-B0 dan Swin Transformer untuk Klasifikasi Citra Sitologi Serviks*
- 5 bagian utama, 7 tabel, 2 gambar, 16 referensi
- ±3.500 kata

## Asal angka

Seluruh angka berasal dari eksekusi `../CNN_Swin_SVM_LBC_Experiment_v2.ipynb` di Google Colab:

- `[LANGKAH 0]`–`[LANGKAH 5b]` → `metrics.csv`, `per_class_metrics.csv`
- `[LANGKAH 6b]` → `paired_bootstrap_comparison.csv`
- `[LANGKAH 7]` → `run_summary.json`

Artefak tersimpan di `MyDrive/LBC_CNN_Swin_SVM_Results_v2`. Tidak ada angka yang ditebak.

## Yang belum selesai

Lihat `../../Draft Jurnal - Kerangka.md` bagian *Checklist sebelum submit*. Ringkasnya: email penulis, dua referensi yang belum lengkap, dan verifikasi tata letak di Word (lingkungan pembuatan tidak memiliki Word/LibreOffice).

## Membangun ulang

Skrip pembuat dokumen berada di `C:\Users\HP\AppData\Local\Temp\opencode\build_manuscript.py` (sementara, di luar repo). Bila perlu direproduksi, skrip itu membaca `../template-jepin.docx`, mengosongkan isinya, lalu menulis ulang naskah dengan gaya template. Untuk versi yang dapat dipertahankan, salin skrip tersebut ke folder ini.
