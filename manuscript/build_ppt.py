"""Membangun PPT mini project di atas template PPT IPB."""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATE = Path(r"D:\_Kuliah S2\Template PPT IPB.pptx")
FIG = HERE / "figures"
OUT = HERE / "Presentasi Mini Project - CNN vs Swin LBC.pptx"

NAVY = RGBColor(0x0E, 0x28, 0x41)
BLUE = RGBColor(0x26, 0x3C, 0x92)
BLUE2 = RGBColor(0x4D, 0x68, 0xD1)
GREY = RGBColor(0x59, 0x59, 0x59)
RED = RGBColor(0xB0, 0x3A, 0x2E)
GREEN = RGBColor(0x1E, 0x6F, 0x3C)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

prs = Presentation(str(TEMPLATE))

# buang seluruh slide template, pertahankan master + layout
xml_slides = prs.slides._sldIdLst
for sld in list(xml_slides):
    rId = sld.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
    prs.part.drop_rel(rId)
    xml_slides.remove(sld)

# indeks layout (0-based)
L_TITLE, L_BLANK, L_SECTION = 2, 3, 9
L_CONTENT, L_TWO = 10, 11
L_CLOSING = 16


def drop_empty(slide):
    for ph in list(slide.placeholders):
        if not ph.has_text_frame or not ph.text_frame.text.strip():
            ph._element.getparent().remove(ph._element)


def add_logo(slide):
    """Layout Blank pada template tidak memuat logo IPB; tambahkan manual."""
    slide.shapes.add_picture(str(HERE / "figures" / "ipb_logo.png"),
                             Inches(0.463), Inches(0.360),
                             width=Inches(1.592), height=Inches(0.417))


def slide_with_title(layout_idx, title, size=30, color=NAVY):
    s = add_slide(layout_idx)
    set_title(s, title, size=size, color=color)
    drop_empty(s)
    return s


def add_slide(layout_idx):
    return prs.slides.add_slide(prs.slide_layouts[layout_idx])


def set_title(slide, text, size=30, color=NAVY):
    t = slide.shapes.title
    if len(text) > 58:
        size = min(size, 25)
    t.left, t.top = Inches(0.75), Inches(0.62)
    t.width, t.height = Inches(11.6), Inches(1.15)
    tf = t.text_frame
    tf.text = text
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    for r in p.runs:
        r.font.size = Pt(size)
        r.font.bold = True
        r.font.color.rgb = color
    return t


def textbox(slide, left, top, width, height, text, size=16, color=NAVY,
            bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, italic=False):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.text = text
    for p in tf.paragraphs:
        p.alignment = align
        for r in p.runs:
            r.font.size = Pt(size)
            r.font.bold = bold
            r.font.italic = italic
            r.font.color.rgb = color
    return tb


def bullets(slide, left, top, width, height, items, size=17, space=8, color=NAVY):
    """items: str, (level:int, text), atau (label:str, text) untuk label tebal."""
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    first = True
    for it in items:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.space_after = Pt(space)
        if isinstance(it, tuple) and isinstance(it[0], int):
            level, txt = it
            p.level = level
            run = p.add_run()
            run.text = ("- " if level == 0 else "   - ") + txt
            run.font.size = Pt(size - (2 if level else 0))
            run.font.color.rgb = color if level == 0 else GREY
        elif isinstance(it, tuple):
            label, txt = it
            r1 = p.add_run()
            r1.text = label + " - "
            r1.font.size = Pt(size - 1)
            r1.font.bold = True
            r1.font.color.rgb = BLUE
            r2 = p.add_run()
            r2.text = txt
            r2.font.size = Pt(size - 1)
            r2.font.color.rgb = color
        else:
            run = p.add_run()
            run.text = "- " + it
            run.font.size = Pt(size)
            run.font.color.rgb = color
    return tb


def picture(slide, name, left, top, width=None, height=None):
    path = FIG / name
    kw = {}
    if width:
        kw["width"] = Inches(width)
    if height:
        kw["height"] = Inches(height)
    return slide.shapes.add_picture(str(path), Inches(left), Inches(top), **kw)


def table(slide, left, top, width, height, rows, size=12, header=True, col_widths=None):
    shape = slide.shapes.add_table(len(rows), len(rows[0]), Inches(left), Inches(top),
                                   Inches(width), Inches(height))
    tbl = shape.table
    if col_widths:
        total = sum(col_widths)
        for i, w in enumerate(col_widths):
            tbl.columns[i].width = Emu(int(Inches(width) * w / total))
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = tbl.cell(i, j)
            cell.text = str(val)
            cell.margin_left = Inches(0.06)
            cell.margin_right = Inches(0.06)
            cell.margin_top = Inches(0.03)
            cell.margin_bottom = Inches(0.03)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER
            for r in p.runs:
                r.font.size = Pt(size)
                r.font.bold = header and i == 0
                r.font.color.rgb = WHITE if (header and i == 0) else NAVY
            if header and i == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = BLUE
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(0xF4, 0xF6, 0xFB)
    return tbl


def band(slide, text, color=BLUE, left=0.7, top=5.95, width=12.1, height=0.62, size=15):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top),
                                Inches(width), Inches(height))
    sh.fill.solid()
    sh.fill.fore_color.rgb = color
    sh.line.fill.background()
    tf = sh.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.14)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.text = text
    for p in tf.paragraphs:
        for r in p.runs:
            r.font.size = Pt(size)
            r.font.bold = True
            r.font.color.rgb = WHITE


def section(number, title, subtitle):
    s = add_slide(L_SECTION)
    drop_empty(s)
    textbox(s, 0.95, 2.35, 1.6, 1.2, number, size=64, color=BLUE2, bold=True)
    textbox(s, 0.95, 3.45, 10.6, 0.95, title, size=38, color=NAVY, bold=True)
    textbox(s, 0.95, 4.45, 10.6, 0.8, subtitle, size=17, color=GREY, italic=True)
    return s


# ============================================================ 1. COVER
s = add_slide(L_TITLE)
drop_empty(s)
textbox(s, 0.85, 1.55, 11.2, 1.9,
        "Pengaruh Unit Pengelompokan Data terhadap Perbandingan "
        "EfficientNet-B0 dan Swin Transformer untuk Klasifikasi Citra Sitologi Serviks",
        size=30, color=NAVY, bold=True)
textbox(s, 0.85, 3.62, 11.2, 0.6, "Mini Project — Pengenalan Pola", size=18, color=BLUE)
sh = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.85), Inches(4.32), Inches(2.2), Inches(0.05))
sh.fill.solid(); sh.fill.fore_color.rgb = RGBColor(0xFE, 0xD8, 0x0B); sh.line.fill.background()
textbox(s, 0.85, 4.62, 11.2, 0.45, "Ihsan Muhammad Akbar — M0503261058", size=17, color=NAVY, bold=True)
textbox(s, 0.85, 5.10, 11.2, 0.45,
        "Program Studi Magister Ilmu Komputer, Sekolah Pascasarjana, IPB University",
        size=14, color=GREY)
textbox(s, 0.85, 5.52, 11.2, 0.4, "Desember 2026", size=13, color=GREY)

# ============================================================ 2. ALUR
s = slide_with_title(L_CONTENT, "Alur presentasi mengikuti empat kata kunci")
bullets(s, 0.85, 1.75, 5.4, 4.2, [
    (0, "K1 - Citra sitologi serviks berbasis LBC"),
    (1, "urgensi, tujuan, metode, hasil"),
    (0, "K2 - EfficientNet-B0 dan Swin Transformer"),
    (1, "dua paradigma representasi"),
    (0, "K3 - Unit pengelompokan data"),
    (1, "fokus utama penelitian"),
    (0, "K4 - Support Vector Machine"),
    (1, "classifier yang dikendalikan"),
], size=17, space=6)
picture(s, "fig3_komposisi_dataset.png", 6.45, 2.05, width=5.9)
band(s, "Setiap kata kunci dijawab berurutan: pendahuluan, tujuan, metodologi, hasil, diskusi, kesimpulan.")

# ============================================================ SECTION
section("01", "Pendahuluan dan Urgensi", "Mengapa keempat kata kunci ini penting")

# ============================================================ K1 urgensi
s = slide_with_title(L_TWO, "K1 - Sitologi serviks masih menjadi jalur skrining utama")
bullets(s, 0.85, 1.72, 5.5, 4.0, [
    "Kanker serviks: 662.301 kasus baru dan 348.874 kematian (GLOBOCAN 2022)",
    "Cakupan skrining Indonesia 2007–2018 baru 9,8% dari target",
    "Interpretasi manual bergantung keahlian pemeriksa",
    "Variasi antar-pengamat masih ditemukan dalam praktik sitopatologi",
    "Liquid-based cytology (LBC): latar lebih bersih, sel terawetkan lebih baik",
], size=16, space=10)
textbox(s, 6.75, 1.80, 5.7, 0.5, "Peluang analisis berbantuan komputer", size=17, color=BLUE, bold=True)
bullets(s, 6.75, 2.35, 5.7, 3.4, [
    "Citra digital dapat diolah menjadi fitur kuantitatif",
    "Dataset publik memungkinkan pembandingan terbuka",
    "Pertanyaannya bukan lagi “bisa atau tidak”, tetapi “sejauh mana hasilnya dapat dipercaya”",
], size=16, space=12)
band(s, "Kebutuhan: representasi citra yang dapat dibandingkan secara adil, dan evaluasi yang tidak menyesatkan.")

# ============================================================ K1 dataset
s = slide_with_title(L_CONTENT, "K1 - Dataset LBC empat kelas sesuai The Bethesda System")
picture(s, "fig4_contoh_citra.png", 0.60, 2.15, width=7.75)
textbox(s, 8.55, 2.20, 4.30, 3.5,
        "962 citra\n61 slide\n460 pasien\n\nNILM 612 - LSIL 113\nHSIL 163 - SCC 74\n\n"
        "Leica DM 750 / ICC50 HD\n400×, 2048 × 1536 px, JPG",
        size=15, color=NAVY)
band(s, "Diambil sepuluh citra terbaik per slide dengan mikroskop digeser berurutan.", color=BLUE2)

# ============================================================ K1 masalah
s = slide_with_title(L_CONTENT, "K1 - 962 citra, tetapi hanya 61 unit independen")
picture(s, "fig3_komposisi_dataset.png", 0.75, 1.75, width=6.6)
bullets(s, 7.65, 1.95, 4.85, 3.6, [
    "Ukuran slide 2–37 citra, median 15",
    "NILM 43 slide - LSIL 4 - HSIL 10 - SCC 4",
    "0 duplikat SHA-256 → pemeriksaan hash tidak menolong",
    "Korelasi antar-citra satu slide hanya 0,063 → bukan near-duplicate, tetapi berbagi kondisi akuisisi",
], size=15, space=10)
band(s, "Unit dependensi sebenarnya adalah slide, bukan citra.", color=RED)

# ============================================================ K2 urgensi
s = slide_with_title(L_TWO, "K2 - Dua paradigma representasi yang bersaing")
textbox(s, 0.85, 1.68, 5.6, 0.45, "EfficientNet-B0 — konvolusi", size=19, color=BLUE, bold=True)
bullets(s, 0.85, 2.20, 5.6, 3.2, [
    "Inductive bias: lokalitas, ekuivariansi translasi",
    "Hierarki fitur dari tepi hingga objek",
    "Compound scaling: depth, width, resolution",
    "Kuat pada data terbatas",
], size=16, space=9)
textbox(s, 6.75, 1.68, 5.7, 0.45, "Swin Transformer — attention", size=19, color=BLUE, bold=True)
bullets(s, 6.75, 2.20, 5.7, 3.2, [
    "Self-attention pada jendela lokal yang digeser",
    "Patch merging → peta fitur hierarkis seperti CNN",
    "Konteks spasial jarak jauh",
    "Menuntut data dan komputasi lebih besar",
], size=16, space=9)
band(s, "Swin dipilih karena berada di antara CNN dan ViT murni, sehingga perbandingan menjadi bermakna.")

# ============================================================ K2 pipeline
s = add_slide(L_BLANK)
drop_empty(s)
add_logo(s)
textbox(s, 0.85, 0.80, 11.9, 0.8, "K2 - Pipeline yang dikendalikan: hanya backbone yang berbeda",
        size=28, color=NAVY, bold=True)
boxes = [
    ("Citra LBC", "962 citra\n4 kelas", BLUE),
    ("Praproses", "224 × 224\nImageNet norm", BLUE2),
    ("Backbone beku", "EfficientNet-B0 (1280)\nSwin-T (768)", NAVY),
    ("SVM", "StandardScaler\n+ RBF", BLUE),
    ("Evaluasi", "3 protokol\nMacro-F1", BLUE2),
]
x = 0.75
for i, (head, body, col) in enumerate(boxes):
    sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(2.35),
                            Inches(2.05), Inches(1.75))
    sh.fill.solid(); sh.fill.fore_color.rgb = col; sh.line.fill.background()
    tf = sh.text_frame; tf.word_wrap = True
    tf.text = head
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    for r in p.runs:
        r.font.size = Pt(16); r.font.bold = True; r.font.color.rgb = WHITE
    p2 = tf.add_paragraph(); p2.alignment = PP_ALIGN.CENTER
    r2 = p2.add_run(); r2.text = body
    r2.font.size = Pt(11); r2.font.color.rgb = WHITE
    if i < len(boxes) - 1:
        s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + 2.10), Inches(3.05),
                           Inches(0.30), Inches(0.32)).fill.solid()
        s.shapes[-1].fill.fore_color.rgb = GREY
        s.shapes[-1].line.fill.background()
    x += 2.42
bullets(s, 0.85, 4.45, 11.8, 1.4, [
    "Fitur diekstraksi sekali dan di-cache → perbedaan antar-protokol murni berasal dari pembagian data",
    "Scaler hanya difit pada lipatan latih; bobot backbone tidak pernah diperbarui",
], size=15, space=6)
band(s, "Yang bervariasi hanya dua hal: backbone dan unit pengelompokan split.", color=GREEN)

# ============================================================ K3 urgensi
s = slide_with_title(L_CONTENT, "K3 - Kontras 16 poin dalam literatur yang sama")
rows = [
    ["Studi", "Protokol split", "Macro-F1"],
    ["EQS-Net (2026)", "citra / tidak dirinci", "0,99"],
    ["CAMF-Swin (2026)", "citra + holdout", "0,99"],
    ["CytoFormer (2026)", "slide-level", "0,99"],
    ["PapSwin-MatchNet (2026)", "filename-group (61 grup)", "0,639"],
    ["Studi ini — P1", "tingkat citra", "0,94–0,98"],
    ["Studi ini — P2/P3", "tingkat slide", "0,60–0,64"],
]
table(s, 0.85, 1.72, 7.4, 3.6, rows, size=13, col_widths=[3.0, 2.6, 1.6])
bullets(s, 8.55, 1.85, 3.95, 3.8, [
    "Selisih 16 poin tidak dapat dijelaskan oleh arsitektur",
    "Belum ada studi yang menaruh kedua protokol berdampingan",
    "Di sinilah celah penelitian berada",
], size=15, space=12)
band(s, "Celah: mengukur besarnya pengaruh unit pengelompokan, bukan menambah arsitektur baru.", color=RED)

# ============================================================ K3 skema
s = add_slide(L_BLANK)
drop_empty(s)
textbox(s, 0.85, 0.50, 11.9, 0.8, "K3 - Mengapa split tingkat citra membocorkan informasi",
        size=28, color=NAVY, bold=True)
picture(s, "fig5_skema_kebocoran.png", 1.30, 1.62, width=10.7)
band(s, "Satu slide menyumbang 2–37 citra. Jika slide yang sama muncul di latih dan uji, model dapat menghafal penanda per-slide.", top=6.35, height=0.52, size=13)

# ============================================================ K4
s = slide_with_title(L_TWO, "K4 - SVM pada rezim dimensi jauh melebihi sampel")
textbox(s, 0.85, 1.70, 5.6, 0.45, "Mengapa SVM", size=19, color=BLUE, bold=True)
bullets(s, 0.85, 2.22, 5.6, 3.2, [
    "962 sampel vs 768–1280 dimensi (d ≫ n)",
    "Kernel RBF menangani batas keputusan tak linear",
    "Margin maksimum relatif tahan pada data kecil",
    "Lazim dipakai pada studi sitologi berbasis fitur beku",
], size=16, space=9)
textbox(s, 6.75, 1.70, 5.7, 0.45, "Risiko yang harus dikendalikan", size=19, color=RED, bold=True)
bullets(s, 6.75, 2.22, 5.7, 3.2, [
    "Tuning pada data kecil mudah tidak stabil",
    "Kelas timpang (SCC 7,7%) perlu class_weight",
    "Scaler wajib berada di dalam CV",
    "Perlu kontrol: satu konfigurasi tetap untuk kedua backbone",
], size=16, space=9)
band(s, "Karena itu dilaporkan dua konfigurasi: tuned (hasil pencarian) dan fixed (kontrol netral).")

# ============================================================ SECTION 2
section("02", "Tujuan Penelitian", "Empat tujuan yang diturunkan dari kata kunci")

# ============================================================ Tujuan
s = add_slide(L_BLANK)
drop_empty(s)
add_logo(s)
textbox(s, 0.85, 0.80, 11.9, 0.8, "Tujuan penelitian", size=28, color=NAVY, bold=True)
items = [
    ("T1", "Menganalisis karakteristik dataset LBC empat kelas dan mengidentifikasi struktur dependensi slide-nya", BLUE),
    ("T2", "Membandingkan kualitas representasi EfficientNet-B0 dan Swin-T di bawah classifier identik", BLUE2),
    ("T3", "Mengukur besarnya pengaruh unit pengelompokan split terhadap besaran dan arah kesimpulan", RED),
    ("T4", "Menetapkan konfigurasi SVM yang adil dan menguji sensitivitas hasil terhadap proses tuning", NAVY),
]
y = 1.58
for tag, txt, col in items:
    sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.85), Inches(y),
                            Inches(11.9), Inches(0.88))
    sh.fill.solid(); sh.fill.fore_color.rgb = RGBColor(0xF4, 0xF6, 0xFB)
    sh.line.color.rgb = col; sh.line.width = Pt(1.4)
    textbox(s, 1.05, y + 0.20, 0.85, 0.5, tag, size=21, color=col, bold=True)
    textbox(s, 1.95, y + 0.13, 10.6, 0.62, txt, size=15, color=NAVY)
    y += 1.02
band(s, "T3 adalah tujuan utama; T1, T2, dan T4 berperan sebagai prasyarat dan kontrol.", color=RED)

# ============================================================ SECTION 3
section("03", "Metodologi", "Input, proses, output, dan indikator untuk setiap kata kunci")

# ============================================================ M1
s = slide_with_title(L_CONTENT, "M1 - Audit dataset dan penurunan slide_id")
bullets(s, 0.85, 1.70, 5.5, 3.9, [
    ("INPUT", "962 berkas JPG dalam empat folder kelas"),
    ("PROSES", "verifikasi berkas - SHA-256 - parsing nama berkas - uji korelasi antar-citra satu grup"),
    ("OUTPUT", "inventaris citra–slide dengan label dan hash"),
    ("INDIKATOR", "0 berkas rusak - 0 duplikat - 100% terpetakan - jumlah grup < jumlah citra"),
], size=15, space=14)
rows = [
    ["Kelas", "Citra", "Slide"],
    ["NILM", "612", "43"],
    ["LSIL", "113", "4"],
    ["HSIL", "163", "10"],
    ["SCC", "74", "4"],
    ["Total", "962", "61"],
]
table(s, 7.0, 1.78, 5.4, 3.2, rows, size=13, col_widths=[2, 1.4, 1.4])
textbox(s, 7.0, 5.05, 5.4, 0.6, "Selisih 962 vs 963: satu berkas NILM hilang di sumber (NL_1 nomor 3).",
        size=13, color=GREY, italic=True)
band(s, "Hanya satu celah penomoran di seluruh dataset → bukan akibat pemrosesan.")

# ============================================================ M2
s = slide_with_title(L_TWO, "M2 - Ekstraksi fitur beku")
bullets(s, 0.85, 1.72, 5.5, 3.6, [
    ("INPUT", "RGB, rasio aspek dipertahankan → 224 × 168, padding ke 224 × 224, normalisasi ImageNet"),
    ("PROSES", "backbone ImageNet-1K, eval(), kepala diganti identitas, tanpa augmentasi"),
    ("OUTPUT", "vektor fitur per citra (cache .npz)"),
    ("INDIKATOR", "dimensi tepat 1280 / 768 - fitur dapat dipakai ulang lintas protokol"),
], size=15, space=12)
rows = [
    ["Backbone", "Paradigma", "Dimensi"],
    ["EfficientNet-B0", "konvolusi", "1280"],
    ["Swin-T", "shifted-window attention", "768"],
]
table(s, 6.9, 2.10, 5.5, 1.5, rows, size=13, col_widths=[2.2, 2.4, 1.2])
textbox(s, 6.9, 3.85, 5.5, 1.4,
        "Catatan: padding menyisakan ±25% kanvas. Ini keputusan desain agar kedua backbone "
        "menerima masukan identik; sensitivitas resolusi belum diuji.",
        size=13, color=GREY, italic=True)
band(s, "Fitur di-cache sekali → perbedaan hasil antar-protokol bukan berasal dari representasi.", color=GREEN)

# ============================================================ M3
s = slide_with_title(L_CONTENT, "M3 - Tiga protokol pembagian data")
rows = [
    ["Kode", "Unit", "Pembagian", "Ulangan", "Citra uji", "Slide uji"],
    ["P1", "citra", "70/15/15", "5 seed", "145", "52–55"],
    ["P2", "slide", "70/15/15", "5 seed", "150–184", "10"],
    ["P3", "slide", "4-fold CV", "4 lipatan", "223–254", "14–16"],
]
table(s, 0.85, 1.70, 11.9, 1.7, rows, size=14, col_widths=[0.9, 1.1, 1.6, 1.4, 1.4, 1.3])
bullets(s, 0.85, 3.62, 5.8, 2.2, [
    "P1 meniru praktik umum literatur",
    "P2 minimal satu slide per kelas di validasi dan uji",
    "P3 seluruh slide menjadi data uji tepat sekali",
], size=15, space=8)
bullets(s, 6.9, 3.62, 5.6, 2.2, [
    "Verifikasi: irisan himpunan slide antar-subset",
    "P1 = 150 irisan (maksimum teoretis 183)",
    "P2 dan P3 = 0 irisan",
], size=15, space=8)
band(s, "Untuk LSIL dan SCC, P3 setara leave-one-slide-out karena masing-masing hanya empat slide.", color=RED)

# ============================================================ M4
s = slide_with_title(L_TWO, "M4 - Klasifikasi SVM dan dua konfigurasi")
bullets(s, 0.85, 1.72, 5.6, 3.5, [
    ("INPUT", "matriks fitur latih dan label"),
    ("PROSES", "StandardScaler → SVC(RBF); GridSearchCV 32 kombinasi, skor f1_macro"),
    ("OUTPUT", "hiperparameter terpilih dan prediksi per protokol"),
    ("INDIKATOR", "Macro-F1 per konfigurasi - selisih tuned−fixed - skor CV"),
], size=15, space=12)
rows = [
    ["Konfigurasi", "C", "γ", "class_weight"],
    ["tuned", "hasil pencarian", "hasil pencarian", "hasil pencarian"],
    ["fixed", "1", "scale", "balanced"],
]
table(s, 6.9, 1.95, 5.5, 1.5, rows, size=12, col_widths=[1.4, 1.5, 1.4, 1.7])
textbox(s, 6.9, 3.70, 5.5, 1.3,
        "Grid: C ∈ {0,1; 1; 10; 100} × γ ∈ {scale; 0,001; 0,01; 0,1} × class_weight ∈ {None, balanced}",
        size=13, color=GREY, italic=True)
band(s, "fixed adalah kontrol netral: satu konfigurasi untuk kedua backbone.", color=GREEN)

# ============================================================ SECTION 4
section("04", "Hasil", "Jawaban kuantitatif untuk setiap tujuan")

# ============================================================ Hasil utama
s = slide_with_title(L_CONTENT, "H2 - Performa pada tiga protokol")
picture(s, "fig1_macro_f1_protokol.png", 0.65, 1.62, width=6.55)
rows = [
    ["Protokol", "EffNet-B0", "Swin-T"],
    ["P1 citra", "0,9394", "0,9798"],
    ["P2 slide", "0,6055", "0,6376"],
    ["P3 group CV", "0,6024", "0,6198"],
]
table(s, 7.55, 1.95, 4.9, 2.0, rows, size=13, col_widths=[1.8, 1.5, 1.5])
bullets(s, 7.55, 4.20, 4.9, 1.5, [
    "Turun 0,33–0,34 poin pada kedua backbone",
    "Arah penurunan sama besar",
], size=14, space=6)
band(s, "Protokol tingkat citra menaikkan angka hampir satu pertiga, pada kedua arsitektur.", color=RED)

# ============================================================ Hasil delta
s = slide_with_title(L_CONTENT, "H3 - Selisih menyusut dan bisa berbalik arah")
picture(s, "fig2_selisih_ci.png", 0.60, 1.60, width=6.5)
rows = [
    ["Protokol", "Δ rata-rata", "Δ median"],
    ["P1", "+0,0405", "+0,0450"],
    ["P2 fixed", "+0,0321", "+0,0081"],
    ["P2 tuned", "−0,1307", "−0,1513"],
    ["P3", "+0,0174", "+0,0174"],
]
table(s, 7.35, 1.90, 5.1, 2.2, rows, size=13, col_widths=[1.7, 1.7, 1.6])
bullets(s, 7.35, 4.35, 5.1, 1.4, [
    "CI95 mencakup nol pada 4/5 seed P1 dan 3/5 seed P2",
    "Dua seed P2 menunjuk arah berlawanan",
], size=13, space=6)
band(s, "Tidak ada bukti konsisten bahwa salah satu backbone unggul.", color=RED)

# ============================================================ Hasil per kelas
s = slide_with_title(L_CONTENT, "H1 - Recall per kelas: SCC runtuh pada kedua model")
picture(s, "fig6_recall_per_kelas.png", 0.45, 1.95, width=8.55)
bullets(s, 9.05, 1.85, 3.5, 3.9, [
    "NILM tetap > 0,99",
    "LSIL dan HSIL 0,63–0,80",
    "SCC: 0,745–0,945 → 0,124–0,273",
    "Terjadi pada kedua backbone",
    "Hanya 4 slide SCC di seluruh dataset",
], size=14, space=10)
band(s, "Keterbatasan dataset, bukan kelemahan satu arsitektur.", color=RED)

# ============================================================ H4
s = slide_with_title(L_CONTENT, "H4 - Tuning otomatis dapat merugikan")
rows = [
    ["Protokol", "Model", "tuned", "fixed", "Selisih"],
    ["P1", "EfficientNet-B0", "0,9377", "0,9394", "−0,0017"],
    ["P1", "Swin-T", "0,9773", "0,9798", "−0,0025"],
    ["P2", "EfficientNet-B0", "0,6055", "0,6055", "0,0000"],
    ["P2", "Swin-T", "0,4748", "0,6376", "−0,1628"],
]
table(s, 0.85, 1.72, 7.6, 2.4, rows, size=13, col_widths=[1.3, 2.6, 1.2, 1.2, 1.3])
bullets(s, 8.85, 1.85, 3.65, 3.8, [
    "CV grup dengan 41 slide latih sangat bising (0,4240)",
    "Pemilihan hiperparameter menjadi tidak stabil",
    "fixed lebih layak jadi acuan",
], size=14, space=12)
band(s, "Konfigurasi yang ditetapkan sebelum eksperimen lebih dapat dipertanggungjawabkan.", color=GREEN)

# ============================================================ SECTION 5
section("05", "Diskusi", "Mengapa angka berubah dan apa artinya")

# ============================================================ Diskusi
s = slide_with_title(L_TWO, "Diskusi - Apa yang sebenarnya diukur")
bullets(s, 0.85, 1.72, 5.6, 3.9, [
    "Split tingkat citra mengukur kemampuan mengenali slide, bukan sel",
    "Angka 0,94–0,98 adalah artefak protokol",
    "0,60–0,64 konsisten dengan PapSwin-MatchNet (0,6389)",
    "Metrik tidak sepakat: Swin unggul Macro-F1, EfficientNet unggul ROC-AUC",
], size=15, space=12)
textbox(s, 6.75, 1.72, 5.7, 0.5, "Implikasi metodologis", size=18, color=BLUE, bold=True)
bullets(s, 6.75, 2.25, 5.7, 3.4, [
    "Laporkan unit pengelompokan secara eksplisit",
    "Verifikasi jumlah grup < jumlah sampel",
    "Hitung ketidakpastian pada unit grup",
    "Jangan pilih pemenang dari satu metrik",
], size=15, space=10)
band(s, "Pada dataset kecil, protokol evaluasi lebih menentukan daripada pilihan backbone.", color=RED)

# ============================================================ Keterbatasan
s = slide_with_title(L_CONTENT, "Diskusi - Keterbatasan yang dinyatakan terbuka")
bullets(s, 0.85, 1.72, 5.7, 3.9, [
    "Satu dataset publik, tanpa validasi eksternal",
    "61 slide; LSIL dan SCC masing-masing empat slide",
    "slide_id dari nama berkas → bukan patient-level",
    "Hanya dua backbone (satu CNN, satu Transformer)",
    "Padding 224×224 menyisakan ±25% kanvas",
], size=15, space=10)
bullets(s, 6.85, 1.72, 5.6, 3.9, [
    "ROC-AUC dari decision_function, tanpa kalibrasi",
    "Validation dipakai untuk seleksi sekaligus dilaporkan",
    "P3 tanpa tuning terpisah",
    "CI bootstrap P2 tidak informatif (hanya 10 klaster)",
    "Uji signifikansi formal: 20 seed tambahan (CELL 8)",
], size=15, space=10)
band(s, "Dugaan awal bahwa CI protokol citra menyempit semu tidak terkonfirmasi; kebalikannya yang terjadi.")

# ============================================================ SECTION 6
section("06", "Kesimpulan", "Jawaban atas empat tujuan")

# ============================================================ Kesimpulan
s = add_slide(L_BLANK)
drop_empty(s)
add_logo(s)
textbox(s, 0.85, 0.80, 11.9, 0.8, "Kesimpulan", size=28, color=NAVY, bold=True)
concl = [
    ("T1", "962 citra hanya memiliki 61 unit independen; seluruh evaluasi harus berlapis slide.", BLUE),
    ("T2", "Tidak ada bukti konsisten bahwa salah satu backbone unggul pada dataset ini.", BLUE2),
    ("T3", "Unit pengelompokan mengubah besaran dan arah kesimpulan: Δ +0,040 → +0,017, dan −0,131 pada satu konfigurasi.", RED),
    ("T4", "Konfigurasi fixed lebih stabil; tuning otomatis pada CV grup kecil dapat menurunkan kinerja.", NAVY),
]
y = 1.58
for tag, txt, col in concl:
    sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.85), Inches(y),
                            Inches(11.9), Inches(0.88))
    sh.fill.solid(); sh.fill.fore_color.rgb = RGBColor(0xF4, 0xF6, 0xFB)
    sh.line.color.rgb = col; sh.line.width = Pt(1.4)
    textbox(s, 1.05, y + 0.20, 0.85, 0.5, tag, size=21, color=col, bold=True)
    textbox(s, 1.95, y + 0.12, 10.6, 0.66, txt, size=14, color=NAVY)
    y += 1.02
band(s, "Kontribusi: protokol evaluasi, bukan arsitektur baru.", color=GREEN)

# ============================================================ Penutup
s = add_slide(L_CLOSING)
drop_empty(s)
textbox(s, 0.85, 2.15, 11.9, 1.0, "Terima kasih", size=40, color=WHITE, bold=True)
textbox(s, 0.85, 3.25, 11.9, 0.6, "Diskusi dan masukan sangat diharapkan", size=18,
        color=RGBColor(0xE8, 0xE8, 0xE8))
textbox(s, 0.85, 4.55, 11.9, 0.45, "Ihsan Muhammad Akbar — M0503261058", size=16, color=WHITE, bold=True)
textbox(s, 0.85, 5.00, 11.9, 0.45,
        "Magister Ilmu Komputer, IPB University - Desember 2026", size=13,
        color=RGBColor(0xE8, 0xE8, 0xE8))

# pastikan setiap slide berlayout Blank memuat logo IPB
for sl in prs.slides:
    if sl.slide_layout.name != "Blank":
        continue
    has_logo = any(sh.shape_type == 13 and sh.left is not None and sh.left < Inches(2.2)
                   and sh.top < Inches(0.9) for sh in sl.shapes)
    if not has_logo:
        add_logo(sl)

prs.save(str(OUT))
print("saved:", OUT)
print("slides:", len(prs.slides.__iter__.__self__._sldIdLst))
