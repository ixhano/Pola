"""Membangun naskah JEPIN di atas template, mengikuti alur matriks kata kunci."""
import copy
import re
from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

HERE = Path(__file__).resolve().parent
SRC = str(HERE.parent / "template-jepin.docx")
OUT = str(HERE / "Manuskrip JEPIN - CNN vs Swin LBC.docx")
FIG = str(HERE / "figures")

doc = Document(SRC)
body = doc.element.body
children = list(body)

sectpr_1col = None
for ch in children:
    if ch.tag == qn("w:p"):
        pPr = ch.find(qn("w:pPr"))
        if pPr is not None and pPr.find(qn("w:sectPr")) is not None:
            sectpr_1col = copy.deepcopy(pPr.find(qn("w:sectPr")))
            break
assert sectpr_1col is not None
final_sectpr = body.find(qn("w:sectPr"))
assert final_sectpr is not None
for ch in children:
    if ch is not final_sectpr:
        body.remove(ch)


def add_runs(p, text, size=None, bold=False, italic=False):
    """Tambahkan run ke paragraf; ^{...} menjadi superscript."""
    for k, part in enumerate(re.split(r"\^\{([^}]*)\}", text)):
        if not part:
            continue
        r = p.add_run(part)
        r.bold = bold
        r.italic = italic
        if k % 2 == 1:
            r.font.superscript = True
        if size:
            r.font.size = Pt(size)
    return p


def para(text="", style="IEEE Paragraph", bold_prefix=None, size=None,
         align=None, space_before=0, space_after=0, italic=False):
    p = doc.add_paragraph(style=style)
    if bold_prefix:
        r = p.add_run(bold_prefix)
        r.bold = True
        if size:
            r.font.size = Pt(size)
    if text:
        r = p.add_run(text)
        r.italic = italic
        if size:
            r.font.size = Pt(size)
    if align is not None:
        p.alignment = align
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    return p


def mpo(label, text, indent=False):
    """Satu baris INPUT/PROSES/OUTPUT/INDIKATOR dengan label tebal."""
    p = doc.add_paragraph(style="IEEE Paragraph")
    if indent:
        p.paragraph_format.left_indent = Inches(0.18)
    r = p.add_run(label + " \u2014 ")
    r.bold = True
    p.add_run(text)
    p.paragraph_format.space_after = Pt(2)
    return p


def heading(text, level=1):
    return doc.add_paragraph(text, style="IEEE Heading %d" % level)


def caption(text):
    p = doc.add_paragraph(style="IEEE Figure Caption Single-Line")
    p.add_run(text)
    return p


_last_caption = []


def table_caption(text):
    p = doc.add_paragraph(style="IEEE Table Caption")
    p.add_run(text)
    p.paragraph_format.keep_with_next = True
    _last_caption.append(p)
    return p


def add_table(rows, header_rows=1, size=8):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = True
    # baris tidak boleh terpotong antar-halaman
    for row in t.rows:
        trPr = row._tr.get_or_add_trPr()
        cant = OxmlElement("w:cantSplit")
        trPr.append(cant)
    # ulangi baris header pada halaman berikutnya
    if header_rows:
        trPr = t.rows[0]._tr.get_or_add_trPr()
        hdr = OxmlElement("w:tblHeader")
        trPr.append(hdr)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = t.cell(i, j)
            cell.text = ""
            p = cell.paragraphs[0]
            p.style = doc.styles["IEEE Table Header Centered" if i < header_rows
                                 else "IEEE Table Cell"]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if (i < header_rows or j > 0) \
                else WD_ALIGN_PARAGRAPH.LEFT
            add_runs(p, str(val), size=size, bold=(i < header_rows))
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
    # jaga tabel tetap utuh dalam satu halaman
    for row in t.rows[:-1]:
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.keep_with_next = True
    return t


def figure(fname, cap, width=3.05):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(fname, width=Inches(width))
    c = caption(cap)
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return c


# ============================== JUDUL ==============================
doc.add_paragraph(
    "Pengaruh Unit Pengelompokan Data terhadap Perbandingan EfficientNet-B0 dan "
    "Swin Transformer untuk Klasifikasi Citra Sitologi Serviks",
    style="IEEE Title")

p = doc.add_paragraph(style="IEEE Author Name")
p.add_run("Ihsan Muhammad Akbar")
r = p.add_run("1")
r.font.superscript = True

para("1Program Studi Magister Ilmu Komputer, Sekolah Pascasarjana, IPB University, Bogor, Indonesia",
     style="IEEE Author Affiliation")
para("ihsan.akbarr@gmail.com", style="IEEE Author Email")

brk = doc.add_paragraph()
brk.paragraph_format.space_before = Pt(0)
brk.paragraph_format.space_after = Pt(0)
brk._p.get_or_add_pPr().append(sectpr_1col)

# ============================== ABSTRAK ==============================
p = doc.add_paragraph(style="IEEE Abtract")
r = p.add_run("Abstrak\u2014")
r.bold = True
p.add_run(
    "Sitologi serviks berbasis liquid-based cytology (LBC) telah banyak diolah dengan pembelajaran "
    "mendalam, dan laporan akurasi di atas 97% pada dataset publik umumnya dihasilkan dari pembagian "
    "data tingkat citra. Padahal satu slide menyumbang banyak citra, sehingga unit independen yang "
    "sebenarnya adalah slide. Penelitian ini membandingkan EfficientNet-B0 dan Swin Transformer Tiny "
    "sebagai ekstraktor fitur beku, keduanya diklasifikasikan dengan pipeline Support Vector Machine "
    "identik, pada dataset LBC empat kelas berisi 962 citra dari 61 slide. Tiga protokol diuji: P1 "
    "tingkat citra, P2 slide-group, dan P3 cross-validation slide-group. Pada P1, Macro-F1 uji "
    "mencapai 0,9394 (EfficientNet-B0) dan 0,9798 (Swin-T); nilainya turun menjadi 0,6055 dan 0,6376 "
    "pada P2, serta 0,6024 dan 0,6198 pada P3. Recall kelas Squamous Cell Carcinoma turun dari "
    "0,745\u20130,945 menjadi 0,124\u20130,273. Selisih Swin-T dikurangi EfficientNet-B0 menyusut dari "
    "+0,040 menjadi +0,008 pada median P2 dan +0,017 pada P3. Uji Wilcoxon atas 20 seed tambahan "
    "menunjukkan arah selisih yang konsisten positif (p < 0,001 pada P1 dan p = 0,014 pada P2), tetapi "
    "besarannya tidak presisi dan berbalik arah di bawah konfigurasi tuning. Dapat disimpulkan bahwa "
    "pada dataset sitologi berskala kecil, unit pengelompokan pembagian data menentukan besaran maupun "
    "arah kesimpulan perbandingan arsitektur, sehingga pelaporannya bersifat wajib.")

p = doc.add_paragraph(style="IEEE Abtract")
r = p.add_run("Kata kunci\u2014")
r.bold = True
p.add_run("citra sitologi serviks, EfficientNet-B0, Swin Transformer, unit pengelompokan data, "
          "Support Vector Machine")

# ============================== I. PENDAHULUAN ==============================
heading("Pendahuluan", 1)

para("Bagian ini menyusun urgensi penelitian menurut empat kata kunci yang diturunkan dari judul: "
     "citra sitologi serviks berbasis LBC (K1), EfficientNet-B0 dan Swin Transformer (K2), unit "
     "pengelompokan data (K3), serta Support Vector Machine (K4). Setiap kata kunci dilanjutkan pada "
     "Bagian II sampai Bagian VI dengan urutan tujuan, metodologi, hasil, diskusi, dan kesimpulan.")

heading("Urgensi Citra Sitologi Serviks Berbasis LBC (K1)", 2)
para("Kanker serviks masih menjadi permasalahan kesehatan yang penting. Estimasi GLOBOCAN 2022 "
     "mencatat sekitar 662.301 kasus baru dan 348.874 kematian di seluruh dunia. Di Indonesia, "
     "cakupan skrining nasional pada periode 2007\u20132018 baru mencapai 9,8% dari target dan masih "
     "terdapat kesenjangan antarprovinsi. Kondisi tersebut menjadikan pencegahan, skrining, dan "
     "deteksi dini sebagai bagian penting pengendalian kanker serviks [1].")

para("Pemeriksaan sitologi Papanicolaou, termasuk varian liquid-based cytology (LBC), merupakan "
     "salah satu pendekatan skrining utama. Interpretasinya bergantung pada pengamatan morfologi sel "
     "oleh tenaga terlatih, sehingga rentan terhadap variasi antar-pengamat dan beban kerja. "
     "Ketersediaan dataset publik empat kelas sesuai The Bethesda System memungkinkan pembandingan "
     "metode secara terbuka, tetapi karakteristik akuisisinya perlu dipahami lebih dahulu [1], [2].")

heading("Urgensi EfficientNet-B0 dan Swin Transformer (K2)", 2)
para("Dalam analisis citra berbasis pembelajaran mesin, citra perlu direpresentasikan melalui fitur "
     "yang dapat membedakan kelas. Dua paradigma bersaing. Jaringan konvolusi (CNN) membawa inductive "
     "bias lokalitas dan ekuivariansi translasi, sehingga konvergen dengan data terbatas. Transformer "
     "memodelkan hubungan spasial jarak jauh melalui self-attention, tetapi menuntut data dan "
     "komputasi lebih besar.")

para("Swin Transformer menempati posisi antara: attention dibatasi pada jendela lokal yang digeser, "
     "dengan penggabungan patch bertahap sehingga menghasilkan peta fitur hierarkis seperti CNN "
     "[15]. EfficientNet menggunakan compound scaling untuk menyeimbangkan kedalaman, lebar, dan "
     "resolusi [14]. Keduanya telah dipakai pada sitologi serviks, baik sebagai backbone end-to-end "
     "maupun sebagai ekstraktor fitur dengan classifier eksternal [3]\u2013[8], dan varian "
     "multi-skala dikembangkan khusus untuk domain ini [9], [10]. Karena itu, "
     "perbandingan CNN dan Transformer pada domain ini bukan hal baru, dan penelitian ini tidak "
     "mengklaim kebaruan pada kombinasi arsitektur.")

heading("Urgensi Unit Pengelompokan Data (K3)", 2)
para("Persoalan yang diangkat berada pada tingkat metodologis. Citra pada dataset ini diambil "
     "sepuluh buah per slide dengan mikroskop yang digeser berurutan [1]. Jika slide yang sama muncul "
     "pada data latih dan data uji, model dapat memanfaatkan penanda per-slide seperti intensitas "
     "pewarnaan dan pencahayaan yang tidak relevan secara sitologis.")

para("Indikasi besarnya dampak terlihat dari kontras dalam literatur. Studi yang melaporkan akurasi "
     "97\u201399% umumnya memakai pembagian tingkat citra atau tidak merincinya [3], [6], [13], "
     "sedangkan "
     "studi yang secara eksplisit memakai pembagian kelompok berbasis nama berkas pada dataset 962 "
     "citra yang sama hanya memperoleh akurasi 83,33% dan Macro-F1 0,6389 [5]. Selisih sekitar 16 "
     "poin tersebut belum pernah diukur secara terkendali dalam satu eksperimen.")

heading("Urgensi Support Vector Machine (K4)", 2)
para("Dengan 962 sampel dan 768\u20131280 dimensi, klasifikasi berada pada rezim jumlah dimensi jauh "
     "melebihi jumlah sampel (d \u226b n). SVM dengan kernel RBF lazim dipakai pada rezim ini dan "
     "telah dipakai pada studi sitologi berbasis fitur beku [3], [11], [16]. Risikonya, pemilihan "
     "hiperparameter pada data kecil dan berstruktur kelompok mudah menjadi tidak stabil, sehingga "
     "diperlukan konfigurasi kontrol yang ditetapkan sebelum eksperimen.")

heading("Celah Penelitian", 2)
para("Sejauh penelusuran, belum ada studi yang menempatkan pembagian tingkat citra dan pembagian "
     "tingkat slide secara berdampingan pada dataset yang sama dengan backbone dan classifier "
     "dikendalikan, untuk mengukur seberapa besar kesimpulan mengenai keunggulan salah satu paradigma "
     "bergantung pada unit pengelompokan. Penelitian ini mengisi celah tersebut dan tidak mengklaim "
     "kebaruan metode.")

# ============================== II. TUJUAN ==============================
heading("Tujuan Penelitian", 1)

para("Tujuan penelitian diturunkan langsung dari keempat kata kunci dan menjadi acuan pembacaan "
     "Bagian III sampai Bagian VI.")
mpo("T1", "menganalisis karakteristik dataset LBC empat kelas dan mengidentifikasi struktur "
          "dependensi slide-nya.")
mpo("T2", "membandingkan kualitas representasi EfficientNet-B0 dan Swin-T sebagai ekstraktor fitur "
          "beku ketika classifier, prapemrosesan, dan skema evaluasi dikendalikan.")
mpo("T3", "mengukur besarnya pengaruh unit pengelompokan pembagian data terhadap besaran maupun arah "
          "kesimpulan perbandingan arsitektur.")
mpo("T4", "menetapkan konfigurasi SVM yang adil bagi kedua backbone dan menguji sensitivitas hasil "
          "terhadap proses tuning.")
para("T3 merupakan tujuan utama, sedangkan T1, T2, dan T4 berperan sebagai prasyarat dan kontrol.",
     space_before=4)

# ============================== III. METODOLOGI ==============================
heading("Metodologi", 1)

para("Setiap subbagian metodologi diurai menjadi input, proses, output, dan indikator pencapaian "
     "agar keterlacakan setiap tujuan dapat diperiksa.")

heading("Audit Dataset dan Penurunan Identitas Slide (M1)", 2)
para("Data berupa citra sitologi serviks berbasis LBC yang tersedia publik pada Mendeley Data versi "
     "4 dengan DOI 10.17632/zddtpgzv63.4 [2]. Citra diambil menggunakan mikroskop Leica DM 750 dengan "
     "kamera ICC50 HD pada perbesaran 400 kali, resolusi 2048 \u00d7 1536 piksel, dan format JPG [1]. "
     "Distribusi citra dan slide disajikan pada Tabel I.")
mpo("Input", "962 berkas citra JPG dalam empat folder kelas beserta nama berkas.")
mpo("Proses", "verifikasi berkas, perhitungan SHA-256 untuk deteksi duplikat identik, penurunan "
              "identitas slide dari pola nama berkas (NL_n, LSIL_n, HSIL_n, scc_n), pemeriksaan "
              "kontinuitas penomoran, serta uji korelasi antar-citra dalam satu grup untuk membedakan "
              "duplikasi visual dari dependensi akuisisi.")
mpo("Output", "inventaris citra\u2013slide beserta label dan hash.")
mpo("Indikator", "tidak ada berkas rusak, tidak ada duplikat SHA-256, seluruh berkas berhasil "
                 "dipetakan ke identitas slide, dan jumlah grup lebih kecil daripada jumlah citra.")

table_caption("TABEL I\nKomposisi Dataset Berdasarkan Kelas dan Slide")
add_table([
    ["Kelas", "Citra", "Slide"],
    ["NILM", "612", "43"],
    ["LSIL", "113", "4"],
    ["HSIL", "163", "10"],
    ["SCC", "74", "4"],
    ["Total", "962", "61"],
])

para("Dataset sumber dinyatakan memuat 963 citra dengan 613 citra NILM [1]. Salinan yang digunakan "
     "memuat 962 citra. Pemeriksaan kontinuitas penomoran menemukan satu celah pada slide NILM nomor "
     "1, yaitu berkas urutan ketiga, dan tidak ada celah lain pada seluruh dataset. Selisih tersebut "
     "karena itu berasal dari sumber, bukan akibat pemrosesan.", space_before=4)

heading("Ekstraksi Fitur Beku (M2)", 2)
para("Kedua backbone pratlatih ImageNet-1K dipakai dalam kondisi beku: bobot tidak diperbarui, model "
     "dijalankan dalam mode evaluasi, dan kepala klasifikasi diganti fungsi identitas sehingga "
     "keluaran berupa vektor fitur terpooling global. Konfigurasi disajikan pada Tabel II.")
mpo("Input", "citra RGB yang diubah ukurannya dengan interpolasi bikubik sambil mempertahankan rasio "
             "aspek ke 224 \u00d7 168, diberi padding warna rata-rata ImageNet hingga 224 \u00d7 224, "
             "lalu dinormalisasi ImageNet.")
mpo("Proses", "ekstraksi fitur tanpa augmentasi dan tanpa pembaruan bobot, kemudian penyimpanan cache.")
mpo("Output", "matriks fitur 962 \u00d7 1280 untuk EfficientNet-B0 dan 962 \u00d7 768 untuk Swin-T.")
mpo("Indikator", "dimensi keluaran tepat sesuai backbone, dan fitur dapat dipakai ulang lintas "
                 "protokol pembagian data.")

table_caption("TABEL II\nKonfigurasi Ekstraktor Fitur")
add_table([
    ["Backbone", "Paradigma", "Bobot", "Dimensi"],
    ["EfficientNet-B0", "konvolusi", "ImageNet-1K", "1280"],
    ["Swin-T", "hierarchical shifted-window attention", "ImageNet-1K", "768"],
])

para("Karena rasio 4:3 dipertahankan, citra menempati 224 \u00d7 168 piksel dan sekitar seperempat "
     "kanvas berupa padding. Keputusan ini menjaga agar kedua backbone menerima masukan identik, "
     "dengan konsekuensi detail nukleus tereduksi; sensitivitas terhadap resolusi tidak diuji pada "
     "penelitian ini. Fitur diekstraksi satu kali dan disimpan, sehingga perbedaan hasil "
     "antar-protokol hanya berasal dari pembagian data dan classifier.", space_before=4)

heading("Protokol Pembagian Data (M3)", 2)
para("Tiga protokol dijalankan berdampingan pada data dan fitur yang sama seperti disajikan pada "
     "Tabel III. P1 meniru praktik umum literatur dengan pembagian berstratifikasi pada tingkat citra. "
     "P2 membagi pada tingkat slide dengan syarat setiap kelas memiliki sekurangnya satu slide pada "
     "data validasi dan data uji; syarat ini diperlukan karena LSIL dan SCC hanya memiliki empat slide. "
     "P3 memakai cross-validation empat lipatan pada tingkat slide sehingga seluruh slide menjadi data "
     "uji tepat satu kali; untuk LSIL dan SCC, P3 setara dengan leave-one-slide-out.")
mpo("Input", "matriks fitur, label, dan identitas slide untuk 962 citra.")
mpo("Proses", "pembentukan manifest untuk P1 (5 seed), P2 (5 seed), dan P3 (4 lipatan), disertai "
              "penghitungan irisan himpunan slide antar-subset dan perbandingan jumlah grup dengan "
              "jumlah sampel.")
mpo("Output", "manifest pembagian data per protokol dan per seed.")
mpo("Indikator", "irisan slide antar-subset bernilai nol pada protokol grup, dan setiap kelas "
                 "terwakili pada data uji.")

table_caption("TABEL III\nProtokol Pembagian Data")
add_table([
    ["Kode", "Unit", "Pembagian", "Ulangan", "Citra uji", "Slide uji"],
    ["P1", "citra", "70/15/15", "5 seed", "145", "52\u201355"],
    ["P2", "slide", "70/15/15", "5 seed", "150\u2013184", "10"],
    ["P3", "slide", "4-fold CV", "4 lipatan", "223\u2013254", "14\u201316"],
], size=7)

heading("Klasifikasi SVM dan Dua Konfigurasi (M4)", 2)
para("Classifier berupa pipeline StandardScaler dan Support Vector Machine dengan kernel RBF [16]. "
     "Scaler dipasang di dalam pipeline agar hanya difit pada lipatan latih. Tuning memakai "
     "GridSearchCV dengan skor f1_macro dan 32 kombinasi: C \u2208 {0,1; 1; 10; 100}, \u03b3 \u2208 "
     "{scale; 0,001; 0,01; 0,1}, serta class_weight \u2208 {None, balanced}.")
mpo("Input", "matriks fitur latih dan label.")
mpo("Proses", "pencarian hiperparameter pada lipatan latih, lalu pelatihan ulang pada data "
              "latih dan validasi, serta evaluasi satu kali pada data uji. Dua konfigurasi "
              "dilaporkan: tuned (hasil pencarian) dan fixed (C = 1, \u03b3 = scale, "
              "class_weight = balanced untuk kedua backbone).")
mpo("Output", "hiperparameter terpilih, prediksi per protokol, dan nilai metrik.")
mpo("Indikator", "Macro-F1 per konfigurasi, selisih tuned terhadap fixed, dan skor cross-validation "
                 "saat tuning.")

para("Konfigurasi fixed berfungsi sebagai kontrol yang sepenuhnya netral terhadap perbedaan hasil "
     "tuning, sehingga klaim mengenai keunggulan backbone tidak tercampur dengan perbedaan "
     "konfigurasi classifier.", space_before=4)

heading("Metrik dan Ketidakpastian (M5)", 2)
para("Metrik utama adalah Macro-F1, dengan pendukung balanced accuracy, precision dan recall per "
     "kelas, confusion matrix, serta Macro ROC-AUC one-versus-rest. Kinerja dilaporkan sebagai "
     "rata-rata dan simpangan baku lintas seed atau lipatan. Ketidakpastian selisih antar-model "
     "dihitung dengan bootstrap berpasangan 2000 replikasi yang mengambil ulang slide di dalam kelas, "
     "sehingga korelasi antar-citra dalam satu slide ikut diperhitungkan. ROC-AUC dihitung dari skor "
     "decision_function tanpa kalibrasi probabilitas, sehingga nilainya tidak dapat dibandingkan "
     "langsung dengan studi yang melaporkan AUC dari probabilitas Platt.")

para("Ketidakpastian pada dua tingkat diukur secara terpisah karena keduanya menjawab pertanyaan yang "
     "berbeda. Presisi besaran selisih pada satu pembagian data diukur dengan interval bootstrap. "
     "Konsistensi arah selisih lintas pembagian data diukur dengan uji Wilcoxon berpasangan dua sisi "
     "atas selisih Macro-F1 dari 20 seed tambahan (100\u2013119) untuk P1 dan P2. P3 tidak diuji "
     "secara konfirmatori karena hanya tersedia empat lipatan, sehingga p eksak terkecil yang mungkin "
     "adalah 0,125; hasilnya dilaporkan sebagai deskriptif. Uji nonparametrik dipilih karena selisih "
     "berpasangan tidak dapat diasumsikan menyebar normal pada ukuran sampel sekecil ini.")

# ============================== IV. HASIL ==============================
heading("Hasil", 1)

heading("Karakteristik Dataset dan Keterlacakan Pembagian (H1)", 2)
para("Seluruh 962 citra berhasil dibaca, tidak ditemukan berkas rusak, dan tidak ditemukan duplikat "
     "identik berdasarkan SHA-256. Temuan terakhir penting secara metodologis: karena tidak ada "
     "duplikat, pengelompokan berbasis hash tidak dapat berfungsi sebagai proteksi kebocoran. Pada "
     "implementasi awal, penggunaan hash sebagai kunci grup menghasilkan satu grup per citra sehingga "
     "pembagian yang dijalankan sesungguhnya bersifat tingkat citra.")

para("Dataset memiliki 61 slide dengan ukuran 2 sampai 37 citra dan median 15 citra, sebagaimana "
     "disajikan pada Gambar 1. Korelasi antar-citra dalam satu slide rata-rata 0,063, jauh di bawah "
     "ambang duplikasi visual. Dengan demikian, dependensi yang terjadi bukan duplikasi citra, "
     "melainkan kesamaan kondisi akuisisi dalam satu slide.")

figure(FIG + r"\fig3_komposisi_dataset.png",
       "Gambar. 1  Jumlah citra dan slide per kelas. Terdapat 962 citra, tetapi hanya 61 unit "
       "independen.", width=2.9)

para("Pemeriksaan irisan slide mengonfirmasi bahwa protokol tingkat citra tidak mengendalikan "
     "dependensi. Pada P1 ditemukan 150 irisan pasangan slide dan subset dari maksimum teoretis 183, "
     "yang berarti hampir seluruh slide muncul pada lebih dari satu subset. Pada P2 dan P3 irisan "
     "tersebut nol. Ukuran pembagian pada P2 berkisar 150\u2013184 citra uji dari 10 slide, sedangkan "
     "P3 menghasilkan 223\u2013254 citra uji dari 14\u201316 slide per lipatan.")

heading("Performa pada Ketiga Protokol (H2)", 2)
para("Macro-F1 uji pada ketiga protokol disajikan pada Tabel IV dan Gambar 2. Pada P1, EfficientNet-B0 "
     "memperoleh 0,9394 \u00b1 0,0305 dan Swin-T 0,9798 \u00b1 0,0229. Ketika dependensi slide "
     "dikendalikan, nilainya turun tajam: pada P2 menjadi 0,6055 \u00b1 0,1983 dan 0,6376 \u00b1 "
     "0,1439, serta pada P3 menjadi 0,6024 \u00b1 0,1325 dan 0,6198 \u00b1 0,0599. Penurunan sebesar "
     "0,33\u20130,34 poin terjadi pada kedua backbone dengan besaran yang hampir sama.")

table_caption("TABEL IV\nKinerja Uji pada Ketiga Protokol Pembagian Data")
add_table([
    ["Protokol", "Model", "Acc.", "Bal. Acc.", "Macro-F1", "AUC"],
    ["P1", "EfficientNet-B0", "0,9697", "0,9233", "0,9394 \u00b1 0,0305", "0,9946"],
    ["P1", "Swin-T", "0,9903", "0,9784", "0,9798 \u00b1 0,0229", "0,9987"],
    ["P2", "EfficientNet-B0", "0,7658", "0,6467", "0,6055 \u00b1 0,1983", "0,8784"],
    ["P2", "Swin-T", "0,7995", "0,6710", "0,6376 \u00b1 0,1439", "0,8219"],
    ["P3", "EfficientNet-B0", "0,8199", "0,6116", "0,6024 \u00b1 0,1325", "0,8961"],
    ["P3", "Swin-T", "0,8391", "0,6383", "0,6198 \u00b1 0,0599", "0,8692"],
], size=7)

figure(FIG + r"\fig1_macro_f1_protokol.png",
       "Gambar. 2  Macro-F1 uji pada tiga protokol. Batang kesalahan menunjukkan simpangan baku "
       "lintas lima seed (P1, P2) atau empat lipatan (P3).", width=2.9)

para("Temuan yang perlu ditekankan adalah ketidaksepakatan antar-metrik pada protokol yang jujur. "
     "Pada P2 dan P3, Swin-T lebih tinggi Macro-F1, tetapi EfficientNet-B0 lebih tinggi ROC-AUC "
     "(0,8784 berbanding 0,8219 pada P2; 0,8961 berbanding 0,8692 pada P3). Karena kedua metrik "
     "menunjuk arah berbeda, pemilihan model terbaik tidak dapat dilakukan berdasarkan satu metrik.")

heading("Perubahan Selisih dan Interval Kepercayaan (H3)", 2)
para("Selisih Macro-F1 antara Swin-T dan EfficientNet-B0 berubah menurut protokol dan konfigurasi "
     "classifier, seperti disajikan pada Tabel V dan Gambar 3. Pada P1 dengan konfigurasi fixed, "
     "selisih rata-rata +0,0405, tetapi interval kepercayaan 95% mencakup nol pada empat dari lima "
     "seed. Pada P2 dengan konfigurasi yang sama, selisih rata-rata turun menjadi +0,0321 dan "
     "mediannya hanya +0,0081; empat dari lima seed memiliki selisih dalam rentang \u00b10,015, dan "
     "interval kepercayaan mencakup nol pada tiga dari lima seed, sedangkan dua seed lainnya menunjuk "
     "arah berlawanan. Pada P3, selisihnya +0,0174.")

table_caption("TABEL V\nSelisih Macro-F1 (Swin-T \u2212 EfficientNet-B0) per Seed")
add_table([
    ["Protokol", "Konfig.", "Rata-rata", "Median", "Simp. baku", "Lebar IK95"],
    ["P1", "fixed", "+0,0405", "+0,0450", "0,0220", "0,1071"],
    ["P1", "tuned", "+0,0397", "+0,0331", "0,0203", "0,1110"],
    ["P2", "fixed", "+0,0321", "+0,0081", "0,0688", "0,0441"],
    ["P2", "tuned", "\u22120,1307", "\u22120,1513", "0,1170", "0,1059"],
    ["P3", "fixed", "+0,0174", "+0,0174", "\u2014", "\u2014"],
], size=7)

figure(FIG + r"\fig2_selisih_ci.png",
       "Gambar. 3  Selisih Macro-F1 (Swin-T \u2212 EfficientNet-B0) beserta interval kepercayaan 95% "
       "bootstrap per slide untuk setiap seed. Garis vertikal menandai selisih nol.", width=3.0)

para("Uji Wilcoxon berpasangan atas 20 seed tambahan memisahkan dua hal yang sering tercampur dalam "
     "pembacaan interval kepercayaan, yaitu konsistensi arah dan presisi besaran. Hasilnya disajikan "
     "pada Tabel VI. Pada P1 selisih positif pada 18 dari 20 seed dengan p < 0,001. "
     "Pada P2 selisih tetap positif pada 16 dari 20 seed dengan p = 0,014, meskipun simpangan bakunya "
     "(0,0557) lebih dari dua kali simpangan baku P1 (0,0264). P3 tidak diuji karena p eksak terkecil "
     "yang mungkin adalah 0,125; nilai p pada Tabel VI untuk P3 karena itu dikosongkan.",
     space_before=4)

table_caption("TABEL VI\nUji Wilcoxon Berpasangan atas Selisih Macro-F1 (20 Seed Tambahan)")
add_table([
    ["Protokol", "n", "\u0394 rata", "\u0394 med", "Simp. baku", "+/\u2212", "p"],
    ["P1", "20", "+0,0362", "+0,0389", "0,0264", "18/2", "< 0,001"],
    ["P2", "20", "+0,0301", "+0,0185", "0,0557", "16/4", "0,014"],
    ["P3", "4", "+0,0174", "+0,0007", "0,0735", "2/2", "\u2014"],
], size=7)

heading("Sensitivitas Konfigurasi Classifier (H4)", 2)
para("Tabel VII membandingkan konfigurasi tuned dan fixed. Pada P1 perbedaan keduanya dapat "
     "diabaikan. Pada P2, tuning justru memilih hiperparameter yang lebih buruk saat diuji untuk "
     "Swin-T: Macro-F1 0,4748 berbanding 0,6376 pada konfigurasi fixed, dengan selisih \u22120,1628. "
     "Penyebabnya adalah cross-validation pada tingkat grup dengan hanya 41 slide latih, yang "
     "menghasilkan skor validasi sangat bising (Macro-F1 0,4240) sehingga pemilihan hiperparameter "
     "tidak stabil.")

table_caption("TABEL VII\nPerbandingan Konfigurasi Tuned dan Fixed")
add_table([
    ["Protokol", "Model", "tuned", "fixed", "Selisih"],
    ["P1", "EfficientNet-B0", "0,9377", "0,9394", "\u22120,0017"],
    ["P1", "Swin-T", "0,9773", "0,9798", "\u22120,0025"],
    ["P2", "EfficientNet-B0", "0,6055", "0,6055", "0,0000"],
    ["P2", "Swin-T", "0,4748", "0,6376", "\u22120,1628"],
])

para("Recall per kelas disajikan pada Tabel VIII dan Gambar 4. Pola yang paling menonjol adalah "
     "runtuhnya kelas SCC. Pada P1, recall SCC 0,745 untuk EfficientNet-B0 dan 0,945 untuk Swin-T. "
     "Pada P2 dan P3 nilainya turun menjadi 0,124\u20130,273 pada kedua model. Penurunan ini terjadi "
     "pada kedua backbone sehingga bukan ciri satu arsitektur, melainkan konsekuensi dari hanya empat "
     "slide SCC di seluruh dataset.", space_before=4)

table_caption("TABEL VIII\nRecall per Kelas (Rata-rata Lintas Seed atau Lipatan)")
add_table([
    ["Protokol", "Model", "NILM", "LSIL", "HSIL", "SCC"],
    ["P1", "EfficientNet-B0", "0,996", "1,000", "0,952", "0,745"],
    ["P1", "Swin-T", "1,000", "1,000", "0,968", "0,945"],
    ["P2", "EfficientNet-B0", "0,993", "0,671", "0,650", "0,273"],
    ["P2", "Swin-T", "1,000", "0,699", "0,804", "0,182"],
    ["P3", "EfficientNet-B0", "0,993", "0,627", "0,656", "0,170"],
    ["P3", "Swin-T", "0,992", "0,689", "0,748", "0,124"],
], size=7)

figure(FIG + r"\fig4_recall_per_kelas.png",
       "Gambar. 4  Recall per kelas pada tiga protokol (N = NILM, L = LSIL, H = HSIL, "
       "S = SCC). Kelas SCC mengalami penurunan terbesar pada kedua backbone.", width=3.3)

# ============================== V. DISKUSI ==============================
heading("Diskusi", 1)

heading("Mengapa Unit Independen Menentukan (H1)", 2)
para("Citra dari slide yang sama berbagi kondisi akuisisi: intensitas pewarnaan, pencahayaan, "
     "kepadatan sel, dan latar. Ketika slide yang sama muncul di latih dan uji, model dapat "
     "memanfaatkan penanda per-slide yang tidak relevan secara sitologis. Karena citra dalam satu "
     "slide bukan duplikat visual, pemeriksaan duplikat byte tidak akan mendeteksinya. Ini "
     "menjelaskan mengapa proteksi berbasis SHA-256, meskipun dijalankan dengan benar, tidak memadai "
     "pada dataset ini.")

heading("Mengapa Angka Turun dan Metrik Tidak Sepakat (H2)", 2)
para("Perpindahan dari protokol tingkat citra ke slide menurunkan Macro-F1 sekitar 0,33\u20130,34 "
     "poin pada kedua backbone, dan menurunkan recall SCC dari 0,745\u20130,945 menjadi "
     "0,124\u20130,273. Jika penurunan sebesar itu disebabkan perbedaan arsitektur, kita akan "
     "menyimpulkan hal yang sangat berbeda tentang kegunaan kedua model.")

para("Ketidaksepakatan metrik memperkuat tafsir bahwa perbedaannya tipis. Pada P2 dan P3, Swin-T "
     "unggul pada Macro-F1 tetapi EfficientNet-B0 unggul pada ROC-AUC. Kedua metrik mengukur hal "
     "berbeda: Macro-F1 bergantung pada keputusan pada satu ambang, sedangkan ROC-AUC mengukur "
     "kemampuan pemisahan pada seluruh ambang. Ketika keduanya menunjuk arah berlawanan, klaim "
     "keunggulan satu arsitektur tidak dapat dipertahankan.")

heading("Besaran dan Arah Kesimpulan Berubah (H3)", 2)
para("Selisih Swin-T dikurangi EfficientNet-B0 menyusut dari +0,040 pada P1 menjadi +0,017 pada P3, "
     "dan pada konfigurasi tuned di P2 berbalik menjadi \u22120,131. Besaran perubahan itu lebih "
     "besar daripada selisih antar-arsitektur yang hendak diukur, sehingga unit pengelompokan bukan "
     "detail teknis, melainkan penentu kesimpulan.")

para("Satu hal perlu dinyatakan terbuka. Dugaan yang wajar adalah bahwa interval kepercayaan pada "
     "protokol tingkat citra akan menyempit secara semu. Dugaan itu tidak terkonfirmasi: lebar "
     "interval P1 rata-rata 0,107, sedangkan P2 dengan konfigurasi fixed justru lebih sempit, "
     "rata-rata 0,044. Penyebabnya adalah jumlah slide uji pada P2 hanya sepuluh, dan untuk LSIL serta "
     "SCC hanya satu slide, sehingga resampling di dalam satu pembagian tidak mewakili variasi "
     "antar-slide. Konsekuensinya, interval kepercayaan pada kedua protokol tidak dapat dibandingkan "
     "langsung sebagai ukuran ketidakpastian; yang lebih informatif adalah sebaran antar-seed.")

para("Sebaran antar-seed menegaskan hal tersebut. Simpangan baku selisih pada P2 (0,0688) jauh lebih "
     "besar daripada P1 (0,0220), dan satu seed P2 menghasilkan selisih +0,1539 yang jauh di atas "
     "seed lainnya. Dengan hanya sepuluh slide uji, satu slide yang mudah atau sulit dapat menggeser "
     "kesimpulan secara besar. Estimasi P3 yang memakai seluruh slide karena itu lebih dapat "
     "diandalkan meskipun tetap terbatas.")

para("Uji Wilcoxon melengkapi gambaran tersebut dengan memisahkan dua pertanyaan yang berbeda. "
     "Pertanyaan pertama, apakah arah keunggulan Swin-T konsisten, dijawab tegas: ya, pada 18 dari 20 "
     "seed P1 dan 16 dari 20 seed P2. Pertanyaan kedua, seberapa presisi besarannya pada satu pembagian "
     "data, dijawab tegas pula: tidak presisi. Keduanya benar sekaligus karena berasal dari sumber "
     "variasi yang berbeda, yaitu variasi antar-pembagian data dan variasi antar-resample di dalam satu "
     "pembagian. Implikasi praktisnya, signifikansi arah tidak boleh dilaporkan sebagai bukti bahwa "
     "selisihnya besar atau dapat diandalkan untuk memilih model pada satu pembagian tertentu.")

heading("Konsekuensi bagi Praktik Tuning (H4)", 2)
para("Tuning otomatis dengan cross-validation grup yang hanya berisi 41 slide latih menghasilkan "
     "hiperparameter yang lebih buruk saat diuji. Ini bukan keanehan satu kali: skor cross-validation "
     "yang bising membuat pemilihan tidak stabil. Konfigurasi yang ditetapkan sebelum eksperimen lebih "
     "dapat dipertanggungjawabkan sebagai acuan, sedangkan hasil tuning sebaiknya dilaporkan sebagai "
     "analisis sensitivitas.")

heading("Perbandingan dengan Literatur", 2)
para("Angka pada protokol slide sejalan dengan pembanding eksternal. PapSwin-MatchNet melaporkan "
     "Macro-F1 0,6389 untuk dataset 962 citra yang sama dengan pembagian kelompok berbasis nama berkas "
     "[5]. Nilai P2 (0,6055 dan 0,6376) serta P3 (0,6024 dan 0,6198) berada pada kisaran berdekatan "
     "meskipun arsitektur dan classifier berbeda. Kesesuaian ini memperkuat tafsir bahwa kisaran "
     "0,60\u20130,64 mencerminkan performa jujur dataset ini, sedangkan 0,94\u20130,98 merupakan "
     "artefak protokol.")

para("Temuan tersebut konsisten dengan dua hasil literatur lain. Valles-Coral et al. menemukan bahwa "
     "perbedaan antar-backbone tidak signifikan setelah koreksi Holm, dan urutan peringkat berubah "
     "antara evaluasi internal dan locked test [4]. Tolok ukur ISBI 2025 juga melaporkan margin kecil "
     "antararsitektur ketika protokol disamakan [12]. Keduanya menunjuk kesimpulan yang sama: pada "
     "dataset sitologi berskala kecil, pilihan backbone bukan penentu utama kinerja. Hasil uji "
     "Wilcoxon pada penelitian ini sejalan: arah perbedaan konsisten, tetapi besarannya tidak pernah "
     "melampaui 0,04 Macro-F1 pada protokol jujur, sehingga tidak bermakna secara praktis.")

heading("Implikasi dan Keterbatasan", 2)
para("Dari sisi metodologis, ada empat implikasi yang dapat langsung diterapkan. Laporkan unit "
     "pengelompokan secara eksplisit. Verifikasi bahwa jumlah grup lebih kecil daripada jumlah "
     "sampel. Hitung ketidakpastian pada unit grup. Jangan memilih model terbaik berdasarkan satu "
     "metrik saja.")

para("Dari sisi penerapan, sistem yang dibangun di atas dataset ini tidak dapat mengandalkan deteksi "
     "SCC, karena recall kelas tersebut hanya 0,124\u20130,273 pada protokol jujur. Perbedaan biaya "
     "komputasi antar-backbone juga cukup besar (bobot Swin-T sekitar 108 MB berbanding "
     "EfficientNet-B0 sekitar 20 MB) sementara perbedaan kinerjanya tipis, sehingga pemilihan "
     "arsitektur sebaiknya mempertimbangkan efisiensi dan kestabilan.")

para("Keterbatasan penelitian ini perlu dinyatakan. Dataset hanya satu dan publik, tanpa validasi "
     "eksternal. Jumlah slide hanya 61, dengan LSIL dan SCC masing-masing empat slide, sehingga "
     "estimasi untuk kedua kelas tersebut sangat tidak stabil. Identitas pasien tidak tersedia; "
     "pengelompokan diturunkan dari nama berkas sehingga hasil bersifat tingkat slide, bukan tingkat "
     "pasien. Kedua backbone memakai pratlatih ImageNet-1K yang sama jenisnya, namun perbedaan "
     "kualitas pratlatih tetap dapat tercampur dengan perbedaan arsitektur. Prapemrosesan 224 piksel "
     "dengan padding menyisakan sekitar seperempat kanvas dan mereduksi detail nukleus; sensitivitas "
     "terhadap resolusi belum diuji. ROC-AUC dihitung tanpa kalibrasi probabilitas. Data validasi "
     "dipakai untuk seleksi sekaligus dilaporkan sehingga bukan estimasi tak bias. P3 tidak memiliki "
     "tuning terpisah.")

# ============================== VI. KESIMPULAN ==============================
heading("Kesimpulan", 1)

para("Kesimpulan disusun sebagai jawaban langsung atas keempat tujuan yang dirumuskan pada Bagian II.")
mpo("T1", "Dataset LBC empat kelas yang digunakan memuat 962 citra, tetapi hanya 61 slide yang "
          "menjadi unit independen. Tidak ditemukan duplikat identik, sehingga proteksi berbasis hash "
          "tidak berfungsi, dan seluruh evaluasi harus berlapis slide.")
mpo("T2", "Swin-T secara konsisten lebih unggul dalam arah, tetapi besarannya terlalu kecil untuk "
          "bermakna. Pada 20 seed tambahan selisihnya positif pada 18 dari 20 seed di P1 (p < 0,001) "
          "dan 16 dari 20 seed di P2 (p = 0,014), namun median P2 hanya +0,019 dan pada konfigurasi "
          "tuning selisihnya berbalik menjadi \u22120,131.")
mpo("T3", "Unit pengelompokan mengubah besaran maupun arah kesimpulan: Macro-F1 turun "
          "0,33\u20130,34 poin, selisih antar-backbone menyusut dari +0,040 menjadi +0,017, dan recall "
          "SCC turun dari 0,745\u20130,945 menjadi 0,124\u20130,273. Pelaporan unit pengelompokan "
          "karena itu merupakan syarat interpretasi, bukan formalitas.")
mpo("T4", "Konfigurasi fixed lebih stabil dan layak dijadikan acuan, sedangkan tuning otomatis pada "
          "cross-validation grup kecil dapat menurunkan kinerja hingga 0,1628.")
para("Secara keseluruhan, kontribusi penelitian ini berada pada protokol evaluasi, bukan pada "
     "arsitektur baru. Studi perbandingan arsitektur pada dataset sitologi berskala kecil perlu "
     "melaporkan unit pengelompokan secara eksplisit, memverifikasi bahwa mekanisme pengelompokan "
     "benar-benar aktif, dan menghitung ketidakpastian pada unit tersebut.", space_before=4)

# ============================== REFERENSI ==============================
ref_head = heading("Referensi", 1)
_pPr = ref_head._p.get_or_add_pPr()
_numPr = OxmlElement("w:numPr")
_numId = OxmlElement("w:numId")
_numId.set(qn("w:val"), "0")
_numPr.append(_numId)
_pPr.append(_numPr)

refs = [
 "E. Hussain, L. B. Mahanta, H. Borah, and C. R. Das, \u201cLiquid based-cytology Pap smear dataset "
 "for automated multi-class diagnosis of pre-cancerous and cervical cancer lesions,\u201d Data in "
 "Brief, vol. 30, p. 105589, 2020, doi: 10.1016/j.dib.2020.105589.",

 "E. Hussain, \u201cLiquid based cytology pap smear images for multi-class diagnosis of cervical "
 "cancer (Version 4),\u201d Mendeley Data, 2019, doi: 10.17632/zddtpgzv63.4.",

 "B. Swarnkar, N. Khare, M. Gyanchandani, L. Kumar, and N. Kumar, \u201cEQS-net for feature-optimized "
 "cervical cancer diagnosis using multi-layer fusion and dimensionality reduction,\u201d Discover "
 "Computing, vol. 29, no. 449, 2026, doi: 10.1007/s10791-026-10238-2.",

 "M. A. Valles-Coral, C. Rodriguez, C. Navarro, U. Rom\u00e1n-Concha, and D. Rodriguez, "
 "\u201cComparative evaluation of CNN, Vision Transformer, and Swin Transformer feature "
 "representations with CatBoost for Bethesda classification of multi-cell cervical cytology image "
 "patches,\u201d BioMedInformatics, vol. 6, no. 5, p. 75, 2026, doi: 10.3390/biomedinformatics6050075.",

 "M. S. Bhuiyan, C. Karmakar, A. Rahman, M. S. H. Polash, P. C. Shill, A. S. Alturki, and J. Uddin, "
 "\u201cPapSwin-MatchNet: A dual-expert CNN\u2013Transformer network with spatial correspondence and "
 "adaptive routing for cervical cell classification,\u201d Bioengineering, vol. 13, no. 12, p. 1436, "
 "2026, doi: 10.3390/bioengineering13121436.",

 "M. A. Rahman, M. T. A. Bhuiyan, M. F. I. Khan, M. Z. Uddin, U. T. M. C\u00f4t\u00e9-Allard, and "
 "A. K. M. Masum, \u201cIntegrating domain-specific convolutional features with Swin Transformers for "
 "transparent cervical cancer diagnostics,\u201d Frontiers in Oncology, vol. 16, p. 1878677, 2026, "
 "doi: 10.3389/fonc.2026.1878677.",

 "A. A. Khan, S.-H. Han, N. Ilyas, Y.-M. Lee, and B. Lee, \u201cCervixFormer: A multi-scale Swin "
 "transformer-based cervical Pap-smear WSI classification framework,\u201d Computer Methods and "
 "Programs in Biomedicine, p. 107718, 2023, doi: 10.1016/j.cmpb.2023.107718.",

 "M. A. Alohali et al., \u201cSwin-GA-RF: Genetic algorithm-based Swin Transformer and random forest "
 "for enhancing cervical cancer classification,\u201d Frontiers in Oncology, vol. 14, p. 1392301, "
 "2024, doi: 10.3389/fonc.2024.1392301.",

 "J. Yi, X. Liu, S. Cheng, L. Chen, and S. Zeng, \u201cMulti-scale window transformer for cervical "
 "cytopathology image recognition,\u201d Computational and Structural Biotechnology Journal, vol. 24, "
 "pp. 314\u2013321, 2024, doi: 10.1016/j.csbj.2024.04.028.",

 "E. \u0130lgazi K\u0131l\u0131\u00e7 and \u015e. K\u0131l\u0131\u00e7, \u201cMulti-scale feature "
 "integration with enhanced cytomorph for high-accuracy cervical cytology classification,\u201d PLOS "
 "ONE, vol. 21, no. 6, p. e0351063, 2026, doi: 10.1371/journal.pone.0351063.",

 "A. Srazh, A. Altaibek, M. Nurtas, J. Amankulov, L. Adiat, and K. Akimtay, \u201cDeep learning and "
 "dimensionality reduction using PCA and LDA for cervical cancer diagnosis,\u201d in Proc. Workshop on "
 "Artificial Intelligence (AI 2025), CEUR Workshop Proceedings, vol. 4224, 2026, paper 18. [Online]. "
 "Available: https://ceur-ws.org/Vol-4224/Paper18.pdf",

 "Y. Yamagishi and S. Hanaoka, \u201cBenchmarking image models including CNNs, Transformers, and hybrid "
 "architectures for cervical cell classification,\u201d in Proc. IEEE 22nd Int. Symp. Biomed. Imaging "
 "(ISBI), 2025, pp. 1\u20135, doi: 10.1109/ISBI60581.2025.10980788.",

 "M. A. Valles-Coral et al., \u201cApplication of artificial intelligence in cervical cytology: A "
 "systematic review of deep learning models, datasets, and reported metrics,\u201d Frontiers in Big "
 "Data, vol. 8, p. 1678863, 2026, doi: 10.3389/fdata.2025.1678863.",

 "M. Tan and Q. V. Le, \u201cEfficientNet: Rethinking model scaling for convolutional neural "
 "networks,\u201d in Proc. Int. Conf. Machine Learning, 2019, pp. 6105\u20136114.",

 "Z. Liu et al., \u201cSwin Transformer: Hierarchical vision transformer using shifted windows,\u201d "
 "in Proc. IEEE/CVF Int. Conf. Computer Vision, 2021.",

 "C. Cortes and V. Vapnik, \u201cSupport-vector networks,\u201d Machine Learning, vol. 20, no. 3, "
 "pp. 273\u2013297, 1995.",
]
for r in refs:
    doc.add_paragraph(r, style="IEEE Reference Item")

# ====================== FOOTER: korespondensi ======================
for _sect in doc.sections:
    for _tbl in _sect.footer.tables:
        for _row in _tbl.rows:
            for _cell in _row.cells:
                for _p in _cell.paragraphs:
                    if "Korespondensi" in _p.text:
                        for _r in _p.runs[1:]:
                            _r.text = ""
                        _p.runs[0].text = "Korespondensi : Ihsan Muhammad Akbar"

doc.save(OUT)
print("saved:", OUT)
print("paragraphs:", len(doc.paragraphs), "tables:", len(doc.tables), "sections:", len(doc.sections))
