"""Menomori ulang label [CELL n] agar sama dengan posisi sel (dihitung dari 1)
dan memperbarui seluruh rujukan label di dokumentasi.

Jalankan ulang skrip ini setiap kali jumlah sel markdown berubah.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
NB = HERE / "CNN_Swin_SVM_LBC_Experiment.ipynb"

# label lama -> nomor posisi sel (1-based)
MAP = {
    "0": 5, "1": 7, "2": 9,
    "3a": 11, "3b": 12,
    "4": 15,
    "5a": 17, "5b": 18,
    "6a": 20, "6b": 21,
    "7": 23, "8": 25,
}

LABEL = re.compile(r"\[CELL (3a|3b|5a|5b|6a|6b|\d+)\]")


def sub(text):
    return LABEL.sub(lambda m: "[CELL %d]" % MAP[m.group(1)], text)


nb = json.loads(NB.read_text(encoding="utf-8"))
changed = 0
for c in nb["cells"]:
    src = "".join(c["source"])
    new = sub(src)
    if new != src:
        lines = new.split("\n")
        c["source"] = [l + "\n" for l in lines[:-1]] + [lines[-1]]
        changed += 1

NB.write_text(json.dumps(nb, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("sel notebook diubah:", changed)

DOCS = [
    "README.md",
    "manuscript/README.md",
    "make_scenario_xlsx.py",
    "../Audit Hasil dan Arah Jurnal.md",
    "../Riset Awal CNN Swin SVM.md",
    "../Draft Jurnal - Kerangka.md",
    "../Matriks Penulisan (Prof Taufik).md",
]
for rel in DOCS:
    p = (HERE / rel).resolve()
    if not p.exists():
        continue
    s = p.read_text(encoding="utf-8")
    new = sub(s)
    if new != s:
        p.write_text(new, encoding="utf-8")
        print("diubah:", rel)

# verifikasi: label di dalam sel kode harus sama dengan posisinya
nb = json.loads(NB.read_text(encoding="utf-8"))
bad = []
for i, c in enumerate(nb["cells"]):
    if c["cell_type"] != "code":
        continue
    first = "".join(c["source"]).split("\n")[0]
    m = re.search(r"\[CELL (\d+)\]", first)
    if not m or int(m.group(1)) != i + 1:
        bad.append((i, first))
print("label tidak cocok:", bad if bad else "tidak ada")
