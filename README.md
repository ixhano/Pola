# CNN vs Swin-Tiny + SVM — Colab

Buka `CNN_Swin_SVM_LBC_Experiment.ipynb` di Google Colab, aktifkan GPU, lalu jalankan berurutan. Notebook mencari kelas `NILM`, `LSIL`, `HSIL`, `SCC` di `/content/drive/MyDrive/dataset_cervical` atau `/content/drive/MyDrive/dataset_lbc`. Sesuaikan `DATA_ROOT` jika perlu.

Output/caches/manifest disimpan ke `MyDrive/LBC_CNN_Swin_SVM_Results`. Manifest dipakai ulang jika isi data cocok, sehingga dua extractor memakai split identik. Backbone ImageNet tetap frozen; SVM RBF dituning dengan GridSearchCV.

Lihat catatan riset di `../Riset Awal CNN Swin SVM.md` untuk status gap dan batas klaim. Hasil angka final baru tersedia setelah notebook dijalankan pada dataset Drive.
