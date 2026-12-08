"""Membuat figur tambahan untuk PPT: komposisi dataset, contoh citra, skema kebocoran, recall per kelas."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np
import os
from pathlib import Path
from PIL import Image

OUT = Path(__file__).resolve().parent
DATA = Path(r"D:\_Kuliah S2\Data Mining Terapan\_ipynb\DaMing\Dataset")

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "DejaVu Serif"],
    "font.size": 9,
    "axes.linewidth": 0.6,
})

NAVY = "#0E2841"
BLUE = "#263C92"
BLUE2 = "#4D68D1"
LIGHT = "#768ADB"
YELLOW = "#FED80B"
GREY = "#8C8C8C"

CLASSES = ["NILM", "LSIL", "HSIL", "SCC"]
N_IMG = [612, 113, 163, 74]
N_SLIDE = [43, 4, 10, 4]

# ---------------------------------------------------------------- Gambar 3
fig, ax = plt.subplots(figsize=(4.2, 2.6))
x = np.arange(len(CLASSES))
w = 0.38
b1 = ax.bar(x - w/2, N_IMG, w, label="Citra", color=BLUE, edgecolor="black", linewidth=0.5)
b2 = ax.bar(x + w/2, N_SLIDE, w, label="Slide", color=YELLOW, edgecolor="black", linewidth=0.5)
ax.set_ylabel("Jumlah")
ax.set_xticks(x); ax.set_xticklabels(CLASSES)
ax.set_ylim(0, 700)
ax.grid(axis="y", lw=0.3, alpha=0.4); ax.set_axisbelow(True)
for bars in (b1, b2):
    for r in bars:
        h = r.get_height()
        ax.text(r.get_x() + r.get_width()/2, h + 12, f"{int(h)}", ha="center", va="bottom", fontsize=7)
ax.legend(frameon=False, loc="upper right")
ax.set_title("962 citra, tetapi hanya 61 unit independen", fontsize=9, pad=6)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.tight_layout(pad=0.3)
fig.savefig(OUT / "fig3_komposisi_dataset.png", dpi=400, bbox_inches="tight")
plt.close(fig)

# ---------------------------------------------------------------- Gambar 4
def pick(cls, n=2):
    d = DATA / cls
    files = sorted([f for f in os.listdir(d) if f.lower().endswith(".jpg")])
    # ambil dari slide berbeda agar tidak semua dari slide yang sama
    seen, out = set(), []
    for f in files:
        key = f.split("_")[1].split(" ")[0]
        if key in seen:
            continue
        seen.add(key)
        out.append(f)
        if len(out) == n:
            break
    return [d / f for f in out]

fig, axes = plt.subplots(2, 4, figsize=(8.0, 3.5))
for j, cls in enumerate(CLASSES):
    paths = pick(cls, 2)
    for i, p in enumerate(paths):
        ax = axes[i][j]
        with Image.open(p) as im:
            ax.imshow(im.convert("RGB"))
        ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values():
            s.set_linewidth(0.8)
        if i == 0:
            ax.set_title(cls, fontsize=10, fontweight="bold", color=NAVY, pad=4)
fig.suptitle("Contoh citra per kelas (dua slide berbeda per kelas)",
             fontsize=9, color=NAVY, y=0.98)
fig.tight_layout(pad=0.4)
fig.savefig(OUT / "fig4_contoh_citra.png", dpi=300, bbox_inches="tight")
plt.close(fig)

# ---------------------------------------------------------------- Gambar 6
recall = {
    "P1": {"EfficientNet-B0": [0.996, 1.000, 0.952, 0.745], "Swin-T": [1.000, 1.000, 0.968, 0.945]},
    "P2": {"EfficientNet-B0": [0.993, 0.671, 0.650, 0.273], "Swin-T": [1.000, 0.699, 0.804, 0.182]},
    "P3": {"EfficientNet-B0": [0.993, 0.627, 0.656, 0.170], "Swin-T": [0.992, 0.689, 0.748, 0.124]},
}
fig, axes = plt.subplots(1, 3, figsize=(7.4, 2.9), sharey=True)
x = np.arange(len(CLASSES)); w = 0.38
for ax, proto in zip(axes, ["P1", "P2", "P3"]):
    c = recall[proto]["EfficientNet-B0"]
    s = recall[proto]["Swin-T"]
    ax.bar(x - w/2, c, w, label="EfficientNet-B0", color=BLUE, edgecolor="black", linewidth=0.4)
    ax.bar(x + w/2, s, w, label="Swin-T", color="#DD8452", edgecolor="black", linewidth=0.4)
    ax.set_xticks(x); ax.set_xticklabels(CLASSES, fontsize=6.5, rotation=45, ha="right")
    ax.set_title(proto, fontsize=8.5, color=NAVY)
    ax.set_ylim(0, 1.05)
    ax.grid(axis="y", lw=0.3, alpha=0.4); ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
axes[0].set_ylabel("Recall")
axes[0].legend(frameon=False, fontsize=6.5, loc="upper center", bbox_to_anchor=(1.72, -0.30), ncol=2)
for a in axes:
    a.axvspan(2.55, 3.45, color="#B03A2E", alpha=0.07, zorder=0)
axes[1].text(3, 1.02, "SCC", ha="center", va="bottom", fontsize=7.5,
             color="#B03A2E", fontweight="bold")
fig.tight_layout(pad=0.3)
fig.savefig(OUT / "fig6_recall_per_kelas.png", dpi=400, bbox_inches="tight")
plt.close(fig)

print("OK:", sorted(p.name for p in OUT.glob("fig[3-6]*.png")))
