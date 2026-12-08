import copy
from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches, RGBColor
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

# --- simpan sectPr bagian judul (satu kolom), lalu kosongkan seluruh isi template ---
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

def new_para(text="", style="IEEE Paragraph"):
    p = doc.add_paragraph(text, style=style)
    return p

def insert_before_final(el):
    """pindahkan elemen agar berada sebelum sectPr akhir (yaitu di akhir isi)."""
    final_sectpr.addprevious(el)

def para(text="", style="IEEE Paragraph", bold_prefix=None, italic=False, size=None,
         align=None, space_before=0, space_after=0):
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

def heading(text, level=1):
    return doc.add_paragraph(text, style="IEEE Heading %d" % level)

def caption(text):
    p = doc.add_paragraph(style="IEEE Figure Caption Single-Line")
    p.add_run(text)
    return p

def table_caption(text):
    p = doc.add_paragraph(style="IEEE Table Caption")
    p.add_run(text)
    return p

def add_table(rows, widths=None, header_rows=1):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = True
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = t.cell(i, j)
            cell.text = ""
            p = cell.paragraphs[0]
            p.style = doc.styles["IEEE Table Header Centered" if i < header_rows
                                 else "IEEE Table Cell"]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if (i < header_rows or j > 0) \
                else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(str(val))
            r.font.size = Pt(8)
            if i < header_rows:
                r.bold = True
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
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
para("[alamat surel penulis]", style="IEEE Author Email")

# --- penutup bagian judul: section break satu kolom ---
brk = doc.add_paragraph()
brk.paragraph_format.space_before = Pt(0)
brk.paragraph_format.space_after = Pt(0)
brk_pPr = brk._p.get_or_add_pPr()
brk_pPr.append(sectpr_1col)

# ============================== ABSTRAK ==============================
abstract = (
    "Sitologi serviks berbasis liquid-based cytology (LBC) merupakan salah satu modalitas skrining "
    "kanker serviks yang telah banyak diolah dengan pembelajaran mendalam. Laporan akurasi di atas "
    "97% pada dataset publik umumnya dihasilkan dari pembagian data pada tingkat citra, padahal satu "
    "slide menyumbang banyak citra sehingga unit independen yang sebenarnya adalah slide. Penelitian "
    "ini membandingkan EfficientNet-B0 dan Swin Transformer Tiny sebagai ekstraktor fitur beku, "
    "keduanya diklasifikasikan dengan pipeline Support Vector Machine yang identik, pada dataset LBC "
    "empat kelas berisi 962 citra dari 61 slide. Tiga protokol pembagian data diuji: P1 tingkat citra, "
    "P2 slide-group, dan P3 cross-validation slide-group. Pada P1, Macro-F1 uji mencapai 0,9394 "
    "(EfficientNet-B0) dan 0,9798 (Swin-T). Nilai tersebut turun menjadi 0,6055 dan 0,6376 pada P2, "
    "serta 0,6024 dan 0,6198 pada P3. Recall kelas Squamous Cell Carcinoma turun dari 0,745\u20130,945 "
    "menjadi 0,124\u20130,273. Selisih Swin-T dikurangi EfficientNet-B0 menyusut dari +0,040 menjadi "
    "+0,008 pada median P2 dan +0,017 pada P3, dengan interval kepercayaan bootstrap per slide yang "
    "mencakup nol pada empat dari lima seed P1 dan tiga dari lima seed P2. Tidak ditemukan bukti "
    "bahwa salah satu paradigma unggul secara konsisten. Dapat disimpulkan bahwa pada dataset "
    "sitologi berskala kecil, unit pengelompokan pembagian data menentukan besaran maupun arah "
    "kesimpulan perbandingan arsitektur, sehingga pelaporannya bersifat wajib."
)
p = doc.add_paragraph(style="IEEE Abtract")
r = p.add_run("Abstrak\u2014")
r.bold = True
p.add_run(abstract)

p = doc.add_paragraph(style="IEEE Abtract")
r = p.add_run("Kata kunci\u2014")
r.bold = True
p.add_run("sitologi serviks, Swin Transformer, EfficientNet, SVM, kebocoran data, evaluasi model")

# ============================== 1. PENDAHULUAN ==============================
heading("Pendahuluan", 1)

para("Skrining sitologi serviks bertujuan menemukan lesi prakanker sebelum berkembang menjadi "
     "karsinoma. Interpretasi sediaan sitologi bergantung pada penilaian morfologi sel oleh tenaga "
     "terlatih, sehingga rentan terhadap variasi antar-pengamat dan beban kerja. Kondisi tersebut "
     "mendorong pengembangan analisis citra berbantuan komputer, termasuk pada sediaan berbasis "
     "liquid-based cytology (LBC) yang menyediakan latar lebih bersih dan sel yang terawetkan lebih "
     "baik dibandingkan apusan konvensional [1].")

para("Ketersediaan dataset publik memungkinkan pembandingan metode secara terbuka. Dataset LBC "
     "empat kelas yang digunakan dalam penelitian ini memuat 962 citra dari 460 pasien, terbagi "
     "menjadi Negative for Intraepithelial Lesion or Malignancy (NILM), Low-grade Squamous "
     "Intraepithelial Lesion (LSIL), High-grade Squamous Intraepithelial Lesion (HSIL), dan Squamous "
     "Cell Carcinoma (SCC) [1], [2]. Dataset ini telah dipakai berulang kali dengan pendekatan yang "
     "beragam, mulai dari jaringan konvolusi, Transformer, hingga skema hibrida [3]\u2013[6].")

para("Dua paradigma representasi yang paling banyak dibandingkan adalah jaringan konvolusi (CNN) "
     "dan Transformer. CNN membawa inductive bias lokalitas dan ekuivariansi translasi, sedangkan "
     "Transformer memodelkan hubungan spasial jarak jauh melalui self-attention. Swin Transformer "
     "menempati posisi antara: attention dibatasi pada jendela lokal yang digeser, dengan penggabungan "
     "patch bertahap sehingga menghasilkan peta fitur hierarkis seperti CNN [15]. EfficientNet "
     "menggunakan compound scaling untuk menyeimbangkan kedalaman, lebar, dan resolusi [14].")

para("Perbandingan CNN dan Transformer pada sitologi serviks bukan hal baru dan telah dilakukan "
     "pada dataset ini [4], [5], [7], [10]. Karena itu, penelitian ini tidak mengklaim kebaruan pada "
     "kombinasi arsitektur. Persoalan yang diangkat berada pada tingkat metodologis: sebagian besar "
     "studi melaporkan hasil dari pembagian data tingkat citra tanpa menyatakan unit pengelompokan, "
     "padahal citra-citra dalam dataset ini diambil sepuluh buah per slide dengan mikroskop yang "
     "digeser berurutan [1]. Jika slide yang sama muncul pada data latih dan data uji, model dapat "
     "memanfaatkan penanda per-slide yang tidak relevan secara sitologis.")

para("Indikasi besarnya dampak terlihat dari kontras dalam literatur. Studi yang melaporkan akurasi "
     "97\u201399% umumnya memakai pembagian tingkat citra atau tidak merincinya [3], [6], sedangkan "
     "studi yang secara eksplisit memakai pembagian kelompok berbasis nama berkas pada dataset 962 "
     "citra yang sama hanya memperoleh akurasi 83,33% dan Macro-F1 0,6389 [5].")

para("Sejauh penelusuran, belum ada studi yang menempatkan pembagian tingkat citra dan pembagian "
     "tingkat slide secara berdampingan pada dataset yang sama dengan backbone dan classifier "
     "dikendalikan, untuk mengukur seberapa besar kesimpulan mengenai keunggulan salah satu paradigma "
     "bergantung pada unit pengelompokan. Penelitian ini mengisi celah tersebut dengan tiga "
     "pertanyaan: (1) seberapa besar perbedaan Macro-F1 antara embedding beku EfficientNet-B0 dan "
     "Swin-T pada dataset LBC empat kelas; (2) seberapa besar perbedaan itu berubah ketika dependensi "
     "slide dikendalikan; dan (3) apakah kesimpulan mengenai keunggulan salah satu paradigma bertahan "
     "setelah dependensi slide dikendalikan dan ketidakpastian dihitung pada unit slide.")

para("Kontribusi penelitian ini ada tiga. Pertama, perbandingan terkendali dua paradigma "
     "representasi di bawah classifier, prapemrosesan, dan skema tuning yang sama. Kedua, pengukuran "
     "kuantitatif selisih kinerja antara protokol tingkat citra dan tingkat slide pada dataset yang "
     "sama, disertai interval kepercayaan yang dihitung pada unit slide. Ketiga, peragaan bahwa "
     "mekanisme pengelompokan berbasis hash tidak selalu aktif, sehingga verifikasi bahwa jumlah grup "
     "lebih kecil daripada jumlah sampel perlu dilakukan sebelum klaim group split dilaporkan.")

# ============================== 2. TINJAUAN PUSTAKA ==============================
heading("Tinjauan Pustaka", 1)

heading("CNN dan Transfer Learning pada Sitologi Serviks", 2)
para("CNN dengan bobot pratlatih ImageNet lazim dipakai ketika data berlabel terbatas. Variasi "
     "arsitektur terbaik dilaporkan bergantung pada dataset dan konfigurasi kelas, sehingga "
     "keunggulan satu arsitektur tidak dapat digeneralisasi begitu saja [4], [13]. Pendekatan hibrida "
     "yang memisahkan ekstraksi fitur dari keputusan akhir juga banyak dipakai: sebuah backbone "
     "menghasilkan embedding, lalu classifier klasik seperti SVM, Random Forest, atau CatBoost "
     "melakukan klasifikasi [3], [4], [11]. Skema ini memudahkan analisis terkendali karena tahap "
     "representasi dan tahap keputusan dapat divariasikan secara terpisah.")

heading("Transformer dan Swin Transformer", 2)
para("Vision Transformer memodelkan hubungan global melalui self-attention, namun membutuhkan data "
     "dan komputasi lebih besar. Swin Transformer memperkenalkan mekanisme shifted window yang "
     "membatasi attention pada jendela lokal sekaligus memungkinkan interaksi antar-jendela, serta "
     "penggabungan patch bertahap yang menghasilkan representasi hierarkis [15]. Sifat hierarkis ini "
     "membuat Swin lebih dekat dengan CNN dibandingkan ViT murni, dan menjadi alasan Swin banyak "
     "dipakai pada citra sitologi yang menuntut detail morfologi lokal sekaligus konteks spasial.")

para("Pada sitologi serviks, Swin telah dipakai baik sebagai backbone end-to-end maupun sebagai "
     "ekstraktor fitur dengan classifier eksternal. Swin-GA-RF menggabungkan fitur Swin dengan seleksi "
     "fitur genetika dan Random Forest pada SIPaKMeD [8]. CervixFormer memakai Swin multi-skala pada "
     "tingkat whole-slide image dan patch [7]. CAMF-Swin memadukan backbone Swin dengan empat modul "
     "konvolusi domain-spesifik [6]. Studi pembanding yang paling dekat dengan penelitian ini adalah "
     "Valles-Coral et al. [4], yang membandingkan enam backbone termasuk Swin-T dalam kondisi beku "
     "dan fine-tuning parsial dengan CatBoost sebagai classifier bersama, serta Swarnkar et al. [3] "
     "yang memakai fitur beku dari beberapa CNN ringan dengan SVM pada dataset yang sama.")

heading("Protokol Evaluasi dan Kebocoran Data", 2)
para("Sebagian besar studi membandingkan pipeline utuh sehingga beberapa komponen berubah "
     "bersamaan: arsitektur, classifier, prapemrosesan, augmentasi, dan pembagian data. Perbedaan "
     "kinerja karena itu sulit diatribusikan pada mekanisme representasi saja [4], [13]. Studi yang "
     "secara khusus mengendalikan classifier dan pembagian data masih sedikit.")

para("Persoalan kedua adalah unit independensi. Pada dataset sitologi yang berasal dari sediaan "
     "mikroskopis, beberapa citra dapat berasal dari slide yang sama. Pembagian tingkat citra "
     "memungkinkan kebocoran informasi per-slide. CytoFormer memakai cross-validation pada tingkat "
     "pasien/slide untuk dataset ini [10], dan PapSwin-MatchNet memakai pembagian kelompok berbasis "
     "nama berkas dengan 61 grup [5]. Namun keduanya tidak membandingkan hasilnya dengan protokol "
     "tingkat citra, sehingga besaran efek kebocoran tidak terukur.")

para("Pemeriksaan duplikat identik berbasis hash, yang lazim dipakai sebagai proteksi, tidak "
     "menangkap persoalan ini. Citra dari slide yang sama bukan salinan byte-identik, melainkan "
     "lapang pandang berbeda dengan kondisi akuisisi serupa. Proteksi berbasis hash karena itu hanya "
     "efektif jika duplikat identik memang ada.")

# ============================== 3. METODE ==============================
heading("Metode", 1)

heading("Dataset", 2)
para("Data berupa citra sitologi serviks berbasis LBC yang tersedia publik pada Mendeley Data "
     "versi 4 dengan DOI 10.17632/zddtpgzv63.4 [2]. Citra diambil menggunakan mikroskop Leica DM 750 "
     "dengan kamera ICC50 HD pada perbesaran 400 kali, resolusi 2048 \u00d7 1536 piksel, dan format "
     "JPG [1]. Distribusi citra dan slide disajikan pada Tabel I.")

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
     "memuat 962 citra. Pemeriksaan kontinuitas penomoran berkas menemukan satu celah pada slide NILM "
     "nomor 1, yaitu berkas urutan ketiga, dan tidak ada celah lain pada seluruh dataset. Dengan "
     "demikian selisih tersebut berasal dari sumber, bukan akibat pemrosesan.", space_before=4)

para("Identitas slide diturunkan dari pola nama berkas (NL_n, LSIL_n, HSIL_n, scc_n) sehingga "
     "diperoleh 61 slide dengan ukuran 2 sampai 37 citra dan median 15 citra. Berkas yang tidak cocok "
     "pola akan dilaporkan agar tidak ada citra yang hilang tanpa jejak. Identitas pasien tidak "
     "tersedia dan tidak dapat diverifikasi, sehingga seluruh hasil pada penelitian ini bersifat "
     "tingkat slide dan tidak boleh disebut tingkat pasien.")

heading("Prapemrosesan", 2)
para("Setiap citra dikonversi ke RGB, diubah ukurannya dengan interpolasi bikubik sambil "
     "mempertahankan rasio aspek, lalu diberi padding warna rata-rata ImageNet hingga berukuran "
     "224 \u00d7 224 piksel dan dinormalisasi dengan rata-rata dan simpangan baku ImageNet. Tidak ada "
     "augmentasi. Karena rasio 4:3 dipertahankan, citra menempati 224 \u00d7 168 piksel dan sekitar "
     "seperempat kanvas berupa padding. Keputusan ini menjaga agar kedua backbone menerima masukan "
     "yang identik, dengan konsekuensi detail nukleus tereduksi; sensitivitas terhadap resolusi tidak "
     "diuji pada penelitian ini.")

heading("Ekstraktor Fitur", 2)
para("Dua backbone pratlatih ImageNet-1K dipakai dalam kondisi beku: bobot tidak diperbarui, model "
     "dijalankan dalam mode evaluasi, dan kepala klasifikasi diganti dengan fungsi identitas sehingga "
     "keluaran berupa vektor fitur terpooling global. Konfigurasi disajikan pada Tabel II.")

table_caption("TABEL II\nKonfigurasi Ekstraktor Fitur")
add_table([
    ["Backbone", "Paradigma", "Bobot", "Dimensi"],
    ["EfficientNet-B0", "Konvolusi", "ImageNet-1K", "1280"],
    ["Swin-T", "Hierarchical shifted-window attention", "ImageNet-1K", "768"],
])

para("Fitur diekstraksi satu kali untuk seluruh 962 citra dan disimpan dalam cache agar penggantian "
     "protokol pembagian data tidak memerlukan ekstraksi ulang. Dengan demikian, perbedaan hasil "
     "antar-protokol hanya berasal dari pembagian data dan classifier, bukan dari representasi.",
     space_before=4)

heading("Klasifikasi SVM", 2)
para("Classifier berupa pipeline StandardScaler dan Support Vector Machine dengan kernel RBF [16]. "
     "Scaler dipasang di dalam pipeline agar hanya difit pada lipatan latih. Tuning memakai "
     "GridSearchCV dengan skor f1_macro dan grid C \u2208 {0,1; 1; 10; 100}, \u03b3 \u2208 {scale; "
     "0,001; 0,01; 0,1}, serta class_weight \u2208 {None, balanced}, seluruhnya 32 kombinasi.")

para("Dua konfigurasi dilaporkan. Konfigurasi tuned memakai hiperparameter terbaik hasil pencarian "
     "pada protokol yang bersangkutan. Konfigurasi fixed memakai C = 1, \u03b3 = scale, dan "
     "class_weight = balanced untuk kedua backbone, sehingga menjadi kontrol yang sepenuhnya netral "
     "terhadap perbedaan hasil tuning.")

heading("Protokol Pembagian Data", 2)
para("Tiga protokol dijalankan berdampingan seperti disajikan pada Tabel III. P1 meniru praktik "
     "umum literatur dengan pembagian berstratifikasi pada tingkat citra. P2 membagi pada tingkat "
     "slide dengan syarat setiap kelas memiliki sekurangnya satu slide pada data validasi dan data "
     "uji; syarat ini diperlukan karena LSIL dan SCC hanya memiliki empat slide. P3 memakai "
     "cross-validation empat lipatan pada tingkat slide sehingga seluruh slide menjadi data uji tepat "
     "satu kali; untuk LSIL dan SCC, P3 setara dengan leave-one-slide-out.")

table_caption("TABEL III\nProtokol Pembagian Data")
add_table([
    ["Kode", "Unit", "Pembagian", "Ulangan", "Citra uji", "Slide uji"],
    ["P1", "Citra", "70/15/15", "5 seed", "145", "52\u201355"],
    ["P2", "Slide", "70/15/15", "5 seed", "150\u2013184", "10"],
    ["P3", "Slide", "4-fold CV", "4 lipatan", "223\u2013254", "14\u201316"],
])

para("Setiap protokol dijalankan dengan lima seed (P1 dan P2) atau empat lipatan (P3). Protokol "
     "diverifikasi dengan menghitung irisan himpunan slide antar-subset: nilai nol berarti tidak ada "
     "slide yang muncul pada lebih dari satu subset. Jumlah grup juga dibandingkan dengan jumlah "
     "sampel untuk memastikan mekanisme pengelompokan benar-benar aktif.", space_before=4)

heading("Metrik dan Ketidakpastian", 2)
para("Metrik utama adalah Macro-F1, dengan pendukung balanced accuracy, precision dan recall per "
     "kelas, confusion matrix, serta Macro ROC-AUC one-versus-rest. Kinerja dilaporkan sebagai "
     "rata-rata dan simpangan baku lintas seed atau lipatan. Ketidakpastian selisih antar-model "
     "dihitung dengan bootstrap berpasangan 2000 replikasi yang mengambil ulang slide di dalam kelas, "
     "sehingga korelasi antar-citra dalam satu slide ikut diperhitungkan.")

para("ROC-AUC dihitung dari skor decision_function tanpa kalibrasi probabilitas, sehingga nilainya "
     "tidak dapat dibandingkan langsung dengan studi yang melaporkan AUC dari probabilitas Platt.")

# ============================== 4. HASIL DAN PEMBAHASAN ==============================
heading("Hasil dan Pembahasan", 1)

heading("Ukuran Pembagian Data dan Keterlacakan", 2)
para("Seluruh 962 citra berhasil dibaca, tidak ditemukan berkas rusak, dan tidak ditemukan duplikat "
     "identik berdasarkan SHA-256. Temuan terakhir penting secara metodologis: karena tidak ada "
     "duplikat, pengelompokan berbasis hash tidak dapat berfungsi sebagai proteksi kebocoran. Pada "
     "implementasi awal, penggunaan hash sebagai kunci grup menghasilkan satu grup per citra "
     "sehingga pembagian yang dijalankan sesungguhnya bersifat tingkat citra.")

para("Pemeriksaan irisan slide mengonfirmasi hal tersebut. Pada P1 ditemukan 150 irisan pasangan "
     "slide dan subset dari maksimum teoretis 183, yang berarti hampir seluruh slide muncul pada "
     "lebih dari satu subset. Pada P2 dan P3 irisan tersebut nol. Ukuran pembagian pada P2 berkisar "
     "150\u2013184 citra uji dari 10 slide, sedangkan P3 menghasilkan 223\u2013254 citra uji dari "
     "14\u201316 slide per lipatan.")

heading("Performa pada Ketiga Protokol", 2)
para("Macro-F1 uji pada ketiga protokol disajikan pada Tabel IV dan Gambar 1. Pada P1, EfficientNet-B0 "
     "memperoleh 0,9394 \u00b1 0,0305 dan Swin-T 0,9798 \u00b1 0,0229. Ketika dependensi slide "
     "dikendalikan, nilai tersebut turun tajam: pada P2 menjadi 0,6055 \u00b1 0,1983 dan "
     "0,6376 \u00b1 0,1439, dan pada P3 menjadi 0,6024 \u00b1 0,1325 serta 0,6198 \u00b1 0,0599. "
     "Penurunan sebesar 0,33\u20130,34 poin terjadi pada kedua backbone dengan besaran yang hampir "
     "sama.")

table_caption("TABEL IV\nKinerja Uji pada Ketiga Protokol Pembagian Data")
add_table([
    ["Protokol", "Model", "Acc.", "Bal. Acc.", "Macro-F1", "AUC"],
    ["P1", "EfficientNet-B0", "0,9697", "0,9233", "0,9394 \u00b1 0,0305", "0,9946"],
    ["", "Swin-T", "0,9903", "0,9784", "0,9798 \u00b1 0,0229", "0,9987"],
    ["P2", "EfficientNet-B0", "0,7658", "0,6467", "0,6055 \u00b1 0,1983", "0,8784"],
    ["", "Swin-T", "0,7995", "0,6710", "0,6376 \u00b1 0,1439", "0,8219"],
    ["P3", "EfficientNet-B0", "0,8199", "0,6116", "0,6024 \u00b1 0,1325", "0,8961"],
    ["", "Swin-T", "0,8391", "0,6383", "0,6198 \u00b1 0,0599", "0,8692"],
])

figure(FIG + r"\fig1_macro_f1_protokol.png",
       "Gambar. 1  Macro-F1 uji pada tiga protokol pembagian data. Batang kesalahan menunjukkan "
       "simpangan baku lintas lima seed (P1, P2) atau empat lipatan (P3).")

para("Temuan yang perlu ditekankan adalah ketidaksepakatan antar-metrik pada protokol yang jujur. "
     "Pada P2 dan P3, Swin-T lebih tinggi Macro-F1, tetapi EfficientNet-B0 justru lebih tinggi "
     "ROC-AUC (0,8784 berbanding 0,8219 pada P2; 0,8961 berbanding 0,8692 pada P3). Karena kedua "
     "metrik menunjuk arah berbeda, pemilihan model terbaik tidak dapat dilakukan berdasarkan satu "
     "metrik saja.")

heading("Perubahan Selisih dan Interval Kepercayaan", 2)
para("Selisih Macro-F1 antara Swin-T dan EfficientNet-B0 berubah menurut protokol dan konfigurasi "
     "classifier, seperti disajikan pada Tabel V dan Gambar 2. Pada P1 dengan konfigurasi fixed, "
     "selisih rata-rata +0,0405, tetapi interval kepercayaan 95% mencakup nol pada empat dari lima "
     "seed. Pada P2 dengan konfigurasi yang sama, selisih rata-rata turun menjadi +0,0321 dan "
     "mediannya hanya +0,0081; empat dari lima seed memiliki selisih dalam rentang \u00b10,015, dan "
     "interval kepercayaan mencakup nol pada tiga dari lima seed, sedangkan dua seed lainnya menunjuk "
     "arah berlawanan. Pada P3, selisihnya +0,0174.")

table_caption("TABEL V\nSelisih Macro-F1 (Swin-T \u2212 EfficientNet-B0) per Seed")
add_table([
    ["Protokol", "Konfig.", "Rata-rata", "Median", "Simp. baku", "IK95 lebar"],
    ["P1", "fixed", "+0,0405", "+0,0450", "0,0220", "0,1071"],
    ["P1", "tuned", "+0,0397", "+0,0331", "0,0203", "0,1110"],
    ["P2", "fixed", "+0,0321", "+0,0081", "0,0688", "0,0441"],
    ["P2", "tuned", "\u22120,1307", "\u22120,1513", "0,1170", "0,1059"],
    ["P3", "fixed", "+0,0174", "+0,0174", "\u2014", "\u2014"],
])

figure(FIG + r"\fig2_selisih_ci.png",
       "Gambar. 2  Selisih Macro-F1 (Swin-T \u2212 EfficientNet-B0) beserta interval kepercayaan 95% "
       "bootstrap per slide untuk setiap seed. Garis vertikal menandai selisih nol.")

para("Dua hal perlu dinyatakan terbuka. Pertama, dugaan yang wajar adalah bahwa interval kepercayaan "
     "pada protokol tingkat citra akan menyempit secara semu. Dugaan itu tidak terkonfirmasi: lebar "
     "interval P1 rata-rata 0,107, sedangkan P2 dengan konfigurasi fixed justru lebih sempit, "
     "rata-rata 0,044. Penyebabnya adalah jumlah slide uji pada P2 hanya sepuluh, sehingga variasi "
     "antar-slide yang sebenarnya tidak terwakili oleh resampling di dalam satu pembagian. "
     "Konsekuensinya, interval kepercayaan pada kedua protokol tidak dapat dibandingkan secara "
     "langsung sebagai ukuran ketidakpastian; yang lebih informatif adalah sebaran antar-seed.")

para("Kedua, variasi antar-seed pada P2 jauh lebih besar daripada pada P1 (simpangan baku 0,0688 "
     "berbanding 0,0220). Salah satu seed P2 menghasilkan selisih +0,1539 yang jauh di atas seed "
     "lainnya. Ini menunjukkan bahwa dengan hanya sepuluh slide uji, satu slide yang mudah atau sulit "
     "dapat menggeser kesimpulan secara besar. Estimasi P3 yang memakai seluruh slide karena itu lebih "
     "dapat diandalkan meskipun tetap terbatas.")

heading("Performa per Kelas", 2)
para("Recall per kelas disajikan pada Tabel VI. Pola yang paling menonjol adalah runtuhnya kelas SCC. "
     "Pada P1, recall SCC 0,745 untuk EfficientNet-B0 dan 0,945 untuk Swin-T. Pada P2 dan P3 nilainya "
     "turun menjadi 0,124\u20130,273 pada kedua model. Penurunan ini terjadi pada kedua backbone "
     "sehingga bukan ciri satu arsitektur, melainkan konsekuensi dari hanya empat slide SCC di seluruh "
     "dataset.")

table_caption("TABEL VI\nRecall per Kelas (Rata-rata Lintas Seed atau Lipatan)")
add_table([
    ["Protokol", "Model", "NILM", "LSIL", "HSIL", "SCC"],
    ["P1", "EfficientNet-B0", "0,996", "1,000", "0,952", "0,745"],
    ["", "Swin-T", "1,000", "1,000", "0,968", "0,945"],
    ["P2", "EfficientNet-B0", "0,993", "0,671", "0,650", "0,273"],
    ["", "Swin-T", "1,000", "0,699", "0,804", "0,182"],
    ["P3", "EfficientNet-B0", "0,993", "0,627", "0,656", "0,170"],
    ["", "Swin-T", "0,992", "0,689", "0,748", "0,124"],
])

para("Kelas NILM tetap mudah dikenali pada semua protokol, dengan recall di atas 0,99. Kelas LSIL "
     "dan HSIL berada di antaranya, dengan recall 0,63\u20130,80 pada protokol slide. Pola ini "
     "konsisten dengan kesulitan morfologis yang dilaporkan literatur, yaitu tumpang tindih ciri "
     "antara lesi derajat rendah dan tinggi.")

heading("Sensitivitas Konfigurasi Classifier", 2)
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

para("Implikasi metodologisnya jelas: pada dataset kecil dengan struktur kelompok, tuning otomatis "
     "dapat menurunkan kinerja. Konfigurasi yang ditetapkan sebelum eksperimen lebih dapat "
     "dipertanggungjawabkan sebagai acuan, sedangkan hasil tuning sebaiknya dilaporkan sebagai "
     "analisis sensitivitas.")

heading("Pembahasan", 2)
para("Hasil penelitian ini menunjukkan bahwa besaran dan arah kesimpulan perbandingan arsitektur "
     "bergantung pada unit pengelompokan pembagian data. Pada protokol tingkat citra, Swin-T tampak "
     "unggul dengan selisih +0,040, tetapi interval kepercayaan sudah mencakup nol pada empat dari "
     "lima seed. Pada protokol slide, selisihnya menyusut menjadi +0,017 dan pada satu konfigurasi "
     "tuning arahnya berbalik menjadi \u22120,131. Dengan demikian, bahkan pada protokol tingkat "
     "citra pun tidak terdapat bukti yang cukup untuk menyatakan salah satu backbone lebih baik.")

para("Angka pada protokol slide juga sejalan dengan pembanding eksternal. PapSwin-MatchNet melaporkan "
     "Macro-F1 0,6389 untuk dataset 962 citra yang sama dengan pembagian kelompok berbasis nama "
     "berkas [5]. Nilai P2 (0,6055 dan 0,6376) serta P3 (0,6024 dan 0,6198) berada pada kisaran yang "
     "berdekatan meskipun arsitektur dan classifier berbeda. Kesesuaian ini memperkuat tafsir bahwa "
     "kisaran 0,60\u20130,64 mencerminkan performa jujur dataset ini, sedangkan 0,94\u20130,98 "
     "merupakan artefak protokol.")

para("Temuan tersebut konsisten dengan dua hasil literatur lain. Valles-Coral et al. menemukan bahwa "
     "perbedaan antar-backbone tidak signifikan setelah koreksi Holm, dan urutan peringkat berubah "
     "antara evaluasi internal dan locked test [4]. Tolok ukur ISBI 2025 juga melaporkan margin kecil "
     "antararsitektur ketika protokol disamakan [12]. Keduanya menunjuk kesimpulan yang sama: pada "
     "dataset sitologi berskala kecil, pilihan backbone bukan penentu utama kinerja.")

para("Dari sisi penerapan, hasil ini memberi dua peringatan. Pertama, sistem yang dibangun di atas "
     "dataset ini tidak dapat mengandalkan deteksi SCC, karena recall kelas tersebut hanya "
     "0,124\u20130,273 pada protokol jujur. Kedua, perbedaan biaya komputasi antar-backbone cukup "
     "besar (bobot Swin-T sekitar 108 MB berbanding EfficientNet-B0 sekitar 20 MB) sementara "
     "perbedaan kinerjanya tipis, sehingga pemilihan arsitektur sebaiknya mempertimbangkan efisiensi "
     "dan kestabilan, bukan hanya angka akurasi tertinggi.")

para("Keterbatasan penelitian ini perlu dinyatakan. Dataset hanya satu dan publik, tanpa validasi "
     "eksternal. Jumlah slide hanya 61, dengan LSIL dan SCC masing-masing empat slide, sehingga "
     "estimasi untuk kedua kelas tersebut sangat tidak stabil. Identitas pasien tidak tersedia; "
     "pengelompokan diturunkan dari nama berkas sehingga hasil bersifat tingkat slide, bukan tingkat "
     "pasien. Kedua backbone memakai pratlatih ImageNet-1K yang sama jenisnya, namun perbedaan "
     "kualitas pratlatih tetap dapat tercampur dengan perbedaan arsitektur. Prapemrosesan 224 piksel "
     "dengan padding menyisakan sekitar seperempat kanvas dan mereduksi detail nukleus; sensitivitas "
     "terhadap resolusi belum diuji. ROC-AUC dihitung tanpa kalibrasi probabilitas. Terakhir, data "
     "validasi dipakai untuk seleksi sekaligus dilaporkan sehingga bukan estimasi tak bias.")

para("Penelitian lanjutan dapat menempuh tiga arah. Pertama, uji resolusi yang lebih tinggi untuk "
     "memisahkan pengaruh arsitektur dari pengaruh cara masukan ditokenisasi, karena Swin memakai "
     "patch 4 \u00d7 4 yang sensitif terhadap jumlah token. Kedua, penambahan backbone ketiga seperti "
     "ResNet50 atau ConvNeXt-T agar klaim mengenai CNN tidak bergantung pada satu model. Ketiga, "
     "validasi eksternal pada dataset sitologi lain untuk menguji apakah pola yang ditemukan "
     "bertahan.")

# ============================== 5. KESIMPULAN ==============================
heading("Kesimpulan", 1)
para("Penelitian ini membandingkan representasi beku EfficientNet-B0 dan Swin Transformer Tiny "
     "dengan pipeline SVM yang identik pada dataset sitologi LBC empat kelas berisi 962 citra dari 61 "
     "slide. Pada pembagian tingkat citra, Macro-F1 uji mencapai 0,9394 dan 0,9798. Ketika dependensi "
     "slide dikendalikan melalui pembagian slide-group maupun cross-validation slide-group, nilainya "
     "turun menjadi 0,6024\u20130,6055 dan 0,6198\u20130,6376, sementara recall kelas SCC turun dari "
     "0,745\u20130,945 menjadi 0,124\u20130,273. Selisih Swin-T dikurangi EfficientNet-B0 menyusut "
     "dari +0,040 menjadi +0,017 dan pada satu konfigurasi berbalik menjadi \u22120,131.")

para("Dengan demikian, keunggulan salah satu paradigma representasi pada dataset ini tidak bertahan "
     "sebagai temuan yang kokoh ketika dependensi slide dikendalikan. Studi perbandingan arsitektur "
     "pada dataset sitologi berskala kecil perlu melaporkan unit pengelompokan secara eksplisit, "
     "memverifikasi bahwa mekanisme pengelompokan benar-benar aktif, dan menghitung ketidakpastian "
     "pada unit tersebut.")

# ============================== REFERENSI ==============================
ref_head = heading("Referensi", 1)
# heading Referensi tidak diberi nomor (sesuai ketentuan template)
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

 "Multi-scale window transformer for cervical cytopathology image recognition, 2024. [Online]. "
 "Available: https://pmc.ncbi.nlm.nih.gov/articles/PMC11046249/",

 "Multi-scale feature integration with enhanced cytomorph for high-accuracy cervical cytology "
 "classification, PLOS ONE, 2026, doi: 10.1371/journal.pone.0351063.",

 "Deep learning and dimensionality reduction using PCA and LDA for cervical cancer diagnosis, in "
 "CEUR Workshop Proceedings, vol. 4224, paper 18, 2026. [Online]. Available: "
 "https://ceur-ws.org/Vol-4224/Paper18.pdf",

 "Benchmarking image models including CNNs, Transformers, and hybrid architectures for cervical cell "
 "classification, in Proc. IEEE Int. Symp. Biomed. Imaging, 2025, doi: 10.1109/isbi60581.2025.10980788.",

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

doc.save(OUT)
print("saved:", OUT)
print("paragraphs:", len(doc.paragraphs), "tables:", len(doc.tables), "sections:", len(doc.sections))
