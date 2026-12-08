"""Membuat 'Skenario Percobaan.xlsx': desain eksperimen, grid hiperparameter,
hasil tuning, evaluasi berulang, dan uji signifikansi.

Seluruh angka diambil dari eksekusi Colab pada CNN_Swin_SVM_LBC_Experiment_v2.ipynb
(lihat results_v2/ dan keluaran [CELL 5a], [CELL 5b], [CELL 8]).
"""
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = Path(__file__).resolve().parent
OUT = HERE / "Skenario Percobaan.xlsx"

NAVY = "0E2841"
ACCENT = "263C92"
YELLOW = "FED80B"
LIGHT = "E8ECF7"
GREY = "F2F2F2"

F_TITLE = Font(name="Calibri", size=15, bold=True, color=NAVY)
F_SUB = Font(name="Calibri", size=10, italic=True, color="595959")
F_SECTION = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
F_HEAD = Font(name="Calibri", size=9, bold=True, color="FFFFFF")
F_BODY = Font(name="Calibri", size=9)
F_BODY_B = Font(name="Calibri", size=9, bold=True)
F_NOTE = Font(name="Calibri", size=8, italic=True, color="595959")

FILL_SECTION = PatternFill("solid", fgColor=NAVY)
FILL_HEAD = PatternFill("solid", fgColor=ACCENT)
FILL_LIGHT = PatternFill("solid", fgColor=LIGHT)
FILL_GREY = PatternFill("solid", fgColor=GREY)
FILL_WIN = PatternFill("solid", fgColor=YELLOW)

THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)
LEFT = Alignment(horizontal="left", vertical="center", wrap_text=True)
LEFT_TOP = Alignment(horizontal="left", vertical="top", wrap_text=True)


def title(ws, text, sub=None):
    ws["A1"] = text
    ws["A1"].font = F_TITLE
    ws.row_dimensions[1].height = 24
    if sub:
        ws["A2"] = sub
        ws["A2"].font = F_SUB
        ws.row_dimensions[2].height = 16


def section(ws, row, text, ncols):
    ws.cell(row=row, column=1, value=text).font = F_SECTION
    for c in range(1, ncols + 1):
        ws.cell(row=row, column=c).fill = FILL_SECTION
    ws.row_dimensions[row].height = 18
    return row + 1


def header(ws, row, cols):
    for i, name in enumerate(cols, start=1):
        cell = ws.cell(row=row, column=i, value=name)
        cell.font = F_HEAD
        cell.fill = FILL_HEAD
        cell.alignment = CENTER
        cell.border = BORDER
    ws.row_dimensions[row].height = 30
    return row + 1


def rows(ws, row, data, center_from=None, zebra=True):
    for r_i, row_data in enumerate(data):
        for c_i, val in enumerate(row_data, start=1):
            cell = ws.cell(row=row, column=c_i, value=val)
            cell.font = F_BODY
            cell.border = BORDER
            cell.alignment = CENTER if (center_from and c_i >= center_from) else LEFT
            if zebra and r_i % 2 == 1:
                cell.fill = FILL_GREY
        row += 1
    return row


def widths(ws, spec):
    for col, w in spec.items():
        ws.column_dimensions[col].width = w


def note(ws, row, text, span=6):
    ws.cell(row=row, column=1, value=text).font = F_NOTE
    ws.cell(row=row, column=1).alignment = LEFT_TOP
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=span)
    ws.row_dimensions[row].height = 14 * max(1, len(text) // 150 + 1)
    return row + 1


def fmt(ws, first_row, last_row, cols, pattern):
    for r in range(first_row, last_row + 1):
        for c in cols:
            ws.cell(row=r, column=c).number_format = pattern


wb = Workbook()

# ============================================================ 1. PETUNJUK
ws = wb.active
ws.title = "1. Petunjuk"
widths(ws, {"A": 3, "B": 30, "C": 96})
title(ws, "Skenario Percobaan — Frozen EfficientNet-B0 vs Swin-T + SVM",
      "Klasifikasi citra sitologi serviks berbasis LBC, empat kelas (NILM, LSIL, HSIL, SCC)")

r = 4
r = section(ws, r, "TUJUAN DOKUMEN", 3)
ws.cell(row=r, column=2, value="Isi").font = F_BODY_B
ws.cell(row=r, column=3, value="Menjelaskan bagaimana kombinasi hiperparameter dibentuk, diuji, dan dipilih, "
                               "serta bagaimana hasil setiap kombinasi dilaporkan.").font = F_BODY
ws.cell(row=r, column=3).alignment = LEFT_TOP
ws.row_dimensions[r].height = 30
r += 2

r = section(ws, r, "ALUR TIGA TAHAP", 3)
flow = [
    ("Tahap A — Tuning",
     "GridSearchCV atas 32 kombinasi (C x gamma x class_weight) dengan 5 lipatan, dijalankan pada split "
     "seed 42 saja. Tujuan: memperoleh hiperparameter acuan untuk tiap backbone tanpa mengulang 32 fit "
     "pada setiap seed."),
    ("Tahap B — Evaluasi berulang",
     "Setiap backbone dievaluasi pada semua seed/lipatan dengan dua konfigurasi: 'tuned' (hasil Tahap A) "
     "dan 'fixed' (C=1, gamma=scale, class_weight=balanced untuk kedua backbone). 'fixed' adalah kontrol "
     "netral agar perbedaan hasil tidak tercampur perbedaan classifier."),
    ("Tahap C — Uji signifikansi",
     "Uji Wilcoxon berpasangan atas selisih Macro-F1 dari 20 seed tambahan (100-119) untuk P1 dan P2, "
     "memakai konfigurasi 'fixed' saja. P3 tidak diuji karena hanya 4 lipatan (p eksak minimum 0,125)."),
]
for name, desc in flow:
    ws.cell(row=r, column=2, value=name).font = F_BODY_B
    ws.cell(row=r, column=2).alignment = LEFT_TOP
    ws.cell(row=r, column=3, value=desc).font = F_BODY
    ws.cell(row=r, column=3).alignment = LEFT_TOP
    ws.row_dimensions[r].height = 46
    r += 1
r += 1

r = section(ws, r, "DAFTAR SHEET", 3)
sheets = [
    ("2. Desain Eksperimen", "Faktor yang divariasikan dan yang dikendalikan, serta definisi P1/P2/P3."),
    ("3. Grid Hiperparameter", "32 kombinasi SVM beserta kode H01-H32."),
    ("4. Matriks Tuning", "Kombinasi mana yang dievaluasi dan mana yang terpilih pada tiap protokol x backbone."),
    ("5. Tahap A Tuning", "Metode CV, skor CV, dan hiperparameter terpilih per protokol x backbone."),
    ("6. Tahap B Evaluasi", "Macro-F1 dan metrik pendukung untuk setiap protokol x konfigurasi x backbone."),
    ("7. Hasil Utama", "Tabel ringkas yang dipakai di naskah (Tabel IV)."),
    ("8. Seed Tambahan", "Data mentah 20 seed untuk uji Wilcoxon (per seed, per protokol)."),
    ("9. Tahap C Signifikansi", "Ringkasan uji Wilcoxon berpasangan."),
]
r = header(ws, r, ["", "Sheet", "Isi"])
r = rows(ws, r, [[None, a, b] for a, b in sheets], center_from=None)
r += 1

r = section(ws, r, "CATATAN", 3)
notes = [
    "Seluruh angka berasal dari eksekusi notebook di Google Colab (CPU). Tidak ada angka yang ditebak.",
    "Dataset: 962 citra, 61 slide (NILM 43, LSIL 4, HSIL 10, SCC 4). Slide diturunkan dari pola nama berkas.",
    "Hasil bersifat tingkat slide, bukan tingkat pasien; identitas pasien tidak tersedia pada dataset.",
    "P3 tidak memiliki tuning terpisah: konfigurasi 'tuned' sama dengan 'fixed' secara konstruksi.",
    "Seed split P1/P2: 42, 43, 44, 45, 46. Lipatan P3: 4 (LSIL dan SCC masing-masing 4 slide).",
]
for t in notes:
    ws.cell(row=r, column=2, value="•").alignment = CENTER
    ws.cell(row=r, column=3, value=t).font = F_BODY
    ws.cell(row=r, column=3).alignment = LEFT_TOP
    r += 1
ws.sheet_view.showGridLines = False

# ==================================================== 2. DESAIN EKSPERIMEN
ws = wb.create_sheet("2. Desain Eksperimen")
widths(ws, {"A": 26, "B": 16, "C": 34, "D": 62})
title(ws, "Desain Eksperimen", "Faktor yang divariasikan, yang dikendalikan, dan definisi protokol pembagian data")

r = 4
r = section(ws, r, "FAKTOR EKSPERIMEN", 4)
r = header(ws, r, ["Faktor", "Peran", "Level", "Keterangan"])
factors = [
    ["Backbone", "divariasikan", "EfficientNet-B0, Swin-T",
     "Keduanya pratlatih ImageNet-1K dan dipakai beku (bobot tidak diperbarui)."],
    ["Protokol pembagian", "divariasikan", "P1, P2, P3",
     "Unit pengelompokan split: citra (P1) atau slide (P2, P3)."],
    ["Konfigurasi SVM", "divariasikan", "tuned, fixed",
     "tuned = hasil GridSearchCV; fixed = C=1, gamma=scale, class_weight=balanced."],
    ["Seed / lipatan", "divariasikan", "5 seed (P1, P2), 4 lipatan (P3)",
     "Seed 42-46 untuk P1/P2. P3 memakai seluruh slide, tiap slide diuji tepat sekali."],
    ["Pra-pemrosesan", "dikendalikan", "224 x 224",
     "Rasio aspek dipertahankan (224 x 168), padding warna rata-rata ImageNet, normalisasi ImageNet."],
    ["Bobot backbone", "dikendalikan", "ImageNet-1K, beku",
     "Tanpa fine-tuning dan tanpa augmentasi, agar perbandingan hanya mencerminkan representasi."],
    ["Scaler", "dikendalikan", "StandardScaler",
     "Dipasang di dalam pipeline sehingga hanya difit pada lipatan latih."],
    ["Ruang tuning", "dikendalikan", "32 kombinasi",
     "C x gamma x class_weight, sama untuk kedua backbone."],
    ["Metrik utama", "dikendalikan", "Macro-F1",
     "Pendukung: accuracy, balanced accuracy, precision/recall per kelas, Macro ROC-AUC."],
]
r = rows(ws, r, factors, center_from=2)
r += 1

r = section(ws, r, "PROTOKOL PEMBAGIAN DATA", 4)
r = header(ws, r, ["Kode", "Unit", "Pembagian", "Ciri"])
protos = [
    ["P1", "citra", "70/15/15, 5 seed",
     "Stratified split tanpa memperhatikan slide. Meniru praktik mayoritas literatur; dipakai sebagai pembanding."],
    ["P2", "slide", "70/15/15, 5 seed",
     "Split berbasis grup slide. Tiap kelas dipaksa minimal 1 slide di validasi dan uji karena LSIL dan SCC hanya 4 slide."],
    ["P3", "slide", "4-fold CV",
     "Seluruh slide terpakai; tiap slide menjadi data uji tepat satu kali. Untuk LSIL dan SCC setara leave-one-slide-out."],
]
r = rows(ws, r, protos, center_from=1)
r += 1

r = section(ws, r, "UKURAN DATA PER PROTOKOL", 4)
r = header(ws, r, ["Protokol", "Citra uji", "Slide uji", "Catatan"])
sizes = [
    ["P1", "145", "52-55", "Irisan slide latih-uji: 150 pasangan (maksimum teoretis 183) - bukti kebocoran."],
    ["P2", "150-184", "10", "Irisan slide latih-uji: 0. Hanya 10 slide uji, 1 slide untuk LSIL dan SCC."],
    ["P3", "223-254", "14-16", "Irisan 0. Estimasi paling stabil karena seluruh slide dipakai."],
]
r = rows(ws, r, sizes, center_from=2)
ws.sheet_view.showGridLines = False

# ================================================== 3. GRID HIPERPARAMETER
ws = wb.create_sheet("3. Grid Hiperparameter")
widths(ws, {"A": 8, "B": 10, "C": 12, "D": 18, "E": 58})
title(ws, "Grid Hiperparameter SVM", "32 kombinasi = 4 nilai C x 4 nilai gamma x 2 nilai class_weight")

r = 4
r = header(ws, r, ["Kode", "C", "gamma", "class_weight", "Keterangan"])
grid = []
k = 0
for cw in ["None", "balanced"]:
    for c in [0.1, 1, 10, 100]:
        for g in ["scale", 0.001, 0.01, 0.1]:
            k += 1
            note_txt = []
            if c == 1 and g == "scale" and cw == "balanced":
                note_txt.append("sama dengan konfigurasi 'fixed' (kontrol netral)")
            if c == 0.1:
                note_txt.append("regularisasi terkuat")
            if c == 100:
                note_txt.append("regularisasi terlemah")
            if cw == "balanced":
                note_txt.append("bobot kelas terbalik terhadap frekuensi")
            grid.append(["H%02d" % k, c, g, cw, "; ".join(note_txt) or "-"])
start = r
r = rows(ws, r, grid, center_from=1)
fmt(ws, start, r - 1, [2], "0.0##")
r += 1

ws.cell(row=r, column=1, value="Kernel: RBF (radial basis function). decision_function_shape='ovr'. "
                               "Skor tuning: f1_macro. Seleksi: GridSearchCV refit=True.").font = F_NOTE
r += 1
ws.cell(row=r, column=1, value="Konfigurasi 'fixed' dipakai sebagai kontrol agar kedua backbone memakai "
                               "hiperparameter identik, sehingga selisih hasil hanya berasal dari backbone "
                               "dan protokol split.").font = F_NOTE
ws.freeze_panes = "A5"
ws.sheet_view.showGridLines = False

# ===================================================== 4. MATRIKS TUNING
ws = wb.create_sheet("4. Matriks Tuning")
widths(ws, {"A": 8, "B": 15, "C": 11, "D": 15, "E": 19, "F": 13, "G": 19, "H": 13})
title(ws, "Matriks Kombinasi Hiperparameter pada Tahap A",
      "Setiap sel diuji pada 5 lipatan; sel kuning menandai kombinasi yang terpilih (skor CV tertinggi)")

r = 4
r = header(ws, r, ["Kode", "C", "gamma", "class_weight",
                   "P1 · EfficientNet-B0", "P1 · Swin-T",
                   "P2 · EfficientNet-B0", "P2 · Swin-T"])

winners = {
    ("P1", "efficientnet_b0"): (10, "scale", "None"),
    ("P1", "swin_t"): (10, "scale", "None"),
    ("P2", "efficientnet_b0"): (1, "scale", "balanced"),
    ("P2", "swin_t"): (0.1, "scale", "None"),
}
col_map = {5: ("P1", "efficientnet_b0"), 6: ("P1", "swin_t"),
           7: ("P2", "efficientnet_b0"), 8: ("P2", "swin_t")}

for g in grid:
    code, c, gamma, cw = g[0], g[1], g[2], g[3]
    ws.cell(row=r, column=1, value=code).font = F_BODY
    ws.cell(row=r, column=2, value=c).font = F_BODY
    ws.cell(row=r, column=3, value=gamma).font = F_BODY
    ws.cell(row=r, column=4, value=cw).font = F_BODY
    for col, key in col_map.items():
        win = winners[key]
        is_win = (float(c) == float(win[0]) and str(gamma) == str(win[1]) and str(cw) == str(win[2]))
        cell = ws.cell(row=r, column=col, value="TERPILIH" if is_win else "uji")
        cell.font = F_BODY_B if is_win else F_BODY
        if is_win:
            cell.fill = FILL_WIN
        cell.alignment = CENTER
    for col in range(1, 9):
        ws.cell(row=r, column=col).border = BORDER
    ws.cell(row=r, column=2).number_format = "0.0##"
    ws.row_dimensions[r].height = 15
    r += 1

r += 1
r = section(ws, r, "SKOR CV KOMBINASI TERPILIH", 8)
r = header(ws, r, ["Protokol", "Backbone", "C", "gamma", "class_weight", "CV Macro-F1"])
sel = [
    ["P1", "EfficientNet-B0", 10, "scale", "None", 0.9382],
    ["P1", "Swin-T", 10, "scale", "None", 0.9698],
    ["P2", "EfficientNet-B0", 1, "scale", "balanced", 0.4404],
    ["P2", "Swin-T", 0.1, "scale", "None", 0.4240],
]
s0 = r
r = rows(ws, r, sel, center_from=1)
fmt(ws, s0, r - 1, [6], "0.0000")
r += 1
note(ws, r, "P3 tidak memiliki tuning terpisah. Konfigurasi 'tuned' untuk P3 memakai nilai 'fixed' "
            "secara konstruksi, sehingga tidak ada baris P3 pada tabel ini.", span=8)
ws.freeze_panes = "E5"
ws.sheet_view.showGridLines = False

# ==================================================== 5. TAHAP A TUNING
ws = wb.create_sheet("5. Tahap A Tuning")
widths(ws, {"A": 16, "B": 18, "C": 18, "D": 13, "E": 14, "F": 13, "G": 8, "H": 10, "I": 14})
title(ws, "Tahap A — Tuning Hiperparameter",
      "Dijalankan hanya pada split seed 42 untuk tiap protokol dan backbone")

r = 4
r = header(ws, r, ["Protokol", "Backbone", "Metode CV", "Lipatan", "Grid",
                   "CV Macro-F1", "C", "gamma", "class_weight"])
tuning = [
    ["P1_image", "EfficientNet-B0", "StratifiedKFold", 5, 32, 0.9382, 10, "scale", "None"],
    ["P1_image", "Swin-T", "StratifiedKFold", 5, 32, 0.9698, 10, "scale", "None"],
    ["P2_slide_group", "EfficientNet-B0", "GroupKFold", 5, 32, 0.4404, 1, "scale", "balanced"],
    ["P2_slide_group", "Swin-T", "GroupKFold", 5, 32, 0.4240, 0.1, "scale", "None"],
]
s0 = r
r = rows(ws, r, tuning, center_from=1)
fmt(ws, s0, r - 1, [6], "0.0000")
fmt(ws, s0, r - 1, [7], "0.0##")
r += 1

r = section(ws, r, "KONFIGURASI KONTROL (fixed)", 9)
for col, name in enumerate(["Konfigurasi", "C", "gamma", "class_weight"], start=1):
    cell = ws.cell(row=r, column=col, value=name)
    cell.font = F_HEAD
    cell.fill = FILL_HEAD
    cell.alignment = CENTER
    cell.border = BORDER
cell = ws.cell(row=r, column=5, value="Dipakai pada")
cell.font = F_HEAD
cell.fill = FILL_HEAD
cell.alignment = CENTER
cell.border = BORDER
ws.merge_cells(start_row=r, start_column=5, end_row=r, end_column=9)
ws.row_dimensions[r].height = 22
r += 1

for col, val in enumerate(["fixed", 1, "scale", "balanced"], start=1):
    cell = ws.cell(row=r, column=col, value=val)
    cell.font = F_BODY
    cell.alignment = CENTER
    cell.border = BORDER
cell = ws.cell(row=r, column=5, value="P1, P2, P3 untuk kedua backbone")
cell.font = F_BODY
cell.alignment = LEFT
cell.border = BORDER
ws.merge_cells(start_row=r, start_column=5, end_row=r, end_column=9)
ws.row_dimensions[r].height = 18
r += 2
note(ws, r, "GroupKFold dipakai pada P2 karena kelas minoritas hanya memiliki 2 slide di data latih, "
            "sehingga StratifiedGroupKFold tidak dapat membentuk 5 lipatan yang valid.", span=9)
r += 1
note(ws, r, "Skor CV P2 jauh lebih rendah daripada skor uji P1 karena validasi dilakukan pada tingkat "
            "grup slide, bukan citra - inilah sumber utama ketidakstabilan pemilihan hiperparameter.",
     span=9)
ws.freeze_panes = "A5"
ws.sheet_view.showGridLines = False

# =================================================== 6. TAHAP B EVALUASI
ws = wb.create_sheet("6. Tahap B Evaluasi")
widths(ws, {"A": 16, "B": 18, "C": 10, "D": 13, "E": 11, "F": 11, "G": 11, "H": 8,
            "I": 11, "J": 12, "K": 13})
title(ws, "Tahap B — Evaluasi Berulang",
      "Semua seed/lipatan, dua konfigurasi, dua backbone")

r = 4
r = header(ws, r, ["Protokol", "Backbone", "Konfig.", "Macro-F1 rata2", "Simp. baku",
                   "Min", "Maks", "n", "Accuracy", "Bal. Acc", "Macro AUC"])
eval_rows = [
    ["P1_image", "EfficientNet-B0", "fixed", 0.9394, 0.0305, 0.8955, 0.9774, 5, 0.9697, 0.9233, 0.9946],
    ["P1_image", "EfficientNet-B0", "tuned", 0.9377, 0.0192, 0.9102, 0.9606, 5, 0.9683, 0.9187, 0.9948],
    ["P1_image", "Swin-T", "fixed", 0.9798, 0.0229, 0.9405, 1.0000, 5, 0.9903, 0.9784, 0.9987],
    ["P1_image", "Swin-T", "tuned", 0.9773, 0.0225, 0.9405, 1.0000, 5, 0.9890, 0.9754, 0.9987],
    ["P2_slide_group", "EfficientNet-B0", "fixed", 0.6055, 0.1983, 0.3061, 0.8463, 5, 0.7658, 0.6467, 0.8784],
    ["P2_slide_group", "EfficientNet-B0", "tuned", 0.6055, 0.1983, 0.3061, 0.8463, 5, 0.7658, 0.6467, 0.8784],
    ["P2_slide_group", "Swin-T", "fixed", 0.6376, 0.1439, 0.4600, 0.8507, 5, 0.7995, 0.6710, 0.8219],
    ["P2_slide_group", "Swin-T", "tuned", 0.4748, 0.1021, 0.3240, 0.5671, 5, 0.7269, 0.5169, 0.8303],
    ["P3_group_cv", "EfficientNet-B0", "fixed", 0.6024, 0.1325, 0.4219, 0.7307, 4, 0.8199, 0.6116, 0.8961],
    ["P3_group_cv", "EfficientNet-B0", "tuned", 0.6024, 0.1325, 0.4219, 0.7307, 4, 0.8199, 0.6116, 0.8961],
    ["P3_group_cv", "Swin-T", "fixed", 0.6198, 0.0599, 0.5386, 0.6822, 4, 0.8391, 0.6383, 0.8692],
    ["P3_group_cv", "Swin-T", "tuned", 0.6198, 0.0599, 0.5386, 0.6822, 4, 0.8391, 0.6383, 0.8692],
]
s0 = r
r = rows(ws, r, eval_rows, center_from=3)
fmt(ws, s0, r - 1, [4, 5, 6, 7, 9, 10, 11], "0.0000")
r += 1
note(ws, r, "Pada P2, EfficientNet-B0 'tuned' identik dengan 'fixed' karena hasil tuning memilih "
            "C=1, gamma=scale, class_weight=balanced - kebetulan sama dengan konfigurasi kontrol.", span=11)
r += 1
note(ws, r, "Pada P3, 'tuned' sama dengan 'fixed' secara konstruksi karena P3 tidak memiliki tuning terpisah.", span=11)
ws.freeze_panes = "D5"
ws.sheet_view.showGridLines = False

# ======================================================= 7. HASIL UTAMA
ws = wb.create_sheet("7. Hasil Utama")
widths(ws, {"A": 12, "B": 20, "C": 11, "D": 11, "E": 20, "F": 30})
title(ws, "Hasil Utama — Kinerja Uji pada Tiga Protokol",
      "Konfigurasi fixed (kontrol netral). Setara Tabel IV pada naskah.")

r = 4
r = header(ws, r, ["Protokol", "Backbone", "Accuracy", "Bal. Acc", "Macro-F1 (rata2 +- SD)", "Macro AUC"])
main = [
    ["P1", "EfficientNet-B0", 0.9697, 0.9233, "0,9394 +- 0,0305", 0.9946],
    ["P1", "Swin-T", 0.9903, 0.9784, "0,9798 +- 0,0229", 0.9987],
    ["P2", "EfficientNet-B0", 0.7658, 0.6467, "0,6055 +- 0,1983", 0.8784],
    ["P2", "Swin-T", 0.7995, 0.6710, "0,6376 +- 0,1439", 0.8219],
    ["P3", "EfficientNet-B0", 0.8199, 0.6116, "0,6024 +- 0,1325", 0.8961],
    ["P3", "Swin-T", 0.8391, 0.6383, "0,6198 +- 0,0599", 0.8692],
]
s0 = r
r = rows(ws, r, main, center_from=3)
fmt(ws, s0, r - 1, [3, 4, 6], "0.0000")
r += 1

r = section(ws, r, "SELISIH TERHADAP EFFICIENTNET-B0 (fixed)", 6)
r = header(ws, r, ["Protokol", "Delta rata2", "Delta median", "Simp. baku", "Lebar IK95", "Arah"])
delta = [
    ["P1", 0.0405, 0.0450, 0.0220, 0.1071, "Swin-T lebih tinggi"],
    ["P2", 0.0321, 0.0081, 0.0688, 0.0441, "Swin-T lebih tinggi, median sangat kecil"],
    ["P3", 0.0174, 0.0174, None, None, "Swin-T lebih tinggi"],
]
s0 = r
r = rows(ws, r, delta, center_from=1)
fmt(ws, s0, r - 1, [2, 3, 4, 5], "0.0000")
r += 1

r = section(ws, r, "RECALL PER KELAS", 6)
r = header(ws, r, ["Protokol", "Backbone", "NILM", "LSIL", "HSIL", "SCC"])
recall = [
    ["P1", "EfficientNet-B0", 0.996, 1.000, 0.952, 0.745],
    ["P1", "Swin-T", 1.000, 1.000, 0.968, 0.945],
    ["P2", "EfficientNet-B0", 0.993, 0.671, 0.650, 0.273],
    ["P2", "Swin-T", 1.000, 0.699, 0.804, 0.182],
    ["P3", "EfficientNet-B0", 0.993, 0.627, 0.656, 0.170],
    ["P3", "Swin-T", 0.992, 0.689, 0.748, 0.124],
]
s0 = r
r = rows(ws, r, recall, center_from=2)
fmt(ws, s0, r - 1, [3, 4, 5, 6], "0.000")
r += 1
note(ws, r, "Recall SCC jatuh dari 0,745-0,945 pada P1 menjadi 0,124-0,273 pada P2/P3. Penurunan terjadi "
            "pada kedua backbone dan konsisten dengan hanya 4 slide SCC di seluruh dataset.", span=6)
ws.freeze_panes = "A5"
ws.sheet_view.showGridLines = False

# ===================================================== 8. SEED TAMBAHAN
ws = wb.create_sheet("8. Seed Tambahan")
widths(ws, {"A": 14, "B": 8, "C": 13, "D": 13, "E": 12, "F": 10, "G": 10})
title(ws, "Data Mentah Uji Signifikansi (20 Seed Tambahan)",
      "Seed 100-119, konfigurasi fixed, hanya untuk P1 dan P2")

r = 4
r = header(ws, r, ["Protokol", "Seed", "Macro-F1 EffNet", "Macro-F1 Swin-T", "Delta",
                   "Citra uji", "Slide uji"])

import csv

raw = []
csv_path = HERE / "results_v2" / "significance_results.csv"
if csv_path.exists():
    with csv_path.open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            raw.append([
                row["protocol"], int(row["seed"]),
                float(row["macro_f1_efficientnet_b0"]), float(row["macro_f1_swin_t"]),
                float(row["delta"]), int(row["test_images"]), int(row["test_slides"]),
            ])
s0 = r
r = rows(ws, r, raw, center_from=2)
fmt(ws, s0, r - 1, [3, 4, 5], "0.0000")
r += 1
note(ws, r, "Delta = Macro-F1 Swin-T dikurangi Macro-F1 EfficientNet-B0. Nilai positif berarti Swin-T lebih tinggi.", span=7)
ws.freeze_panes = "A5"
ws.sheet_view.showGridLines = False

# ================================================== 9. TAHAP C SIGNIFIKANSI
ws = wb.create_sheet("9. Tahap C Signifikansi")
widths(ws, {"A": 14, "B": 8, "C": 13, "D": 13, "E": 12, "F": 10, "G": 13, "H": 16})
title(ws, "Tahap C — Uji Wilcoxon Berpasangan",
      "Selisih Macro-F1 antar-backbone, dua sisi, konfigurasi fixed")

r = 4
r = header(ws, r, ["Protokol", "n", "Delta rata2", "Delta median", "Simp. baku",
                   "Pos/Neg", "p Wilcoxon", "Kesimpulan"])
signif = [
    ["P1", 20, 0.0362, 0.0389, 0.0264, "18/2", "1,3 x 10^-5", "Arah konsisten positif"],
    ["P2", 20, 0.0301, 0.0185, 0.0557, "16/4", "0,0136", "Arah konsisten positif, simpangan besar"],
    ["P3", 4, 0.0174, 0.0007, 0.0735, "2/2", "tidak diuji", "Deskriptif (p eksak minimum 0,125)"],
]
s0 = r
r = rows(ws, r, signif, center_from=1)
fmt(ws, s0, r - 1, [3, 4, 5], "0.0000")
r += 1

r = section(ws, r, "CARA MEMBACA", 8)
read = [
    ["p-value mengukur konsistensi arah selisih antar-pembagian data, bukan presisi besaran pada satu pembagian."],
    ["Interval bootstrap per seed mengukur presisi besaran pada satu pembagian data."],
    ["Keduanya dilaporkan terpisah karena berasal dari sumber variasi yang berbeda dan tidak saling bertentangan."],
    ["Signifikansi arah tidak boleh dibaca sebagai bukti bahwa selisihnya besar atau layak dijadikan dasar pemilihan model."],
]
for t in read:
    ws.cell(row=r, column=1, value="•").alignment = CENTER
    ws.cell(row=r, column=2, value=t[0]).font = F_BODY
    ws.cell(row=r, column=2).alignment = LEFT_TOP
    ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=8)
    ws.row_dimensions[r].height = 24
    r += 1
ws.freeze_panes = "A5"
ws.sheet_view.showGridLines = False

wb.save(OUT)
print("saved:", OUT)
print("sheets:", wb.sheetnames)
