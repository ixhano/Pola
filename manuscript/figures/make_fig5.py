import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np
from pathlib import Path

OUT = Path(__file__).resolve().parent
plt.rcParams.update({"font.family": "serif",
                     "font.serif": ["Times New Roman", "DejaVu Serif"], "font.size": 9})

NAVY = "#0E2841"
TRAIN = "#263C92"     # latih
VAL = "#FED80B"       # validasi
TEST = "#B03A2E"      # uji
GREY = "#8C8C8C"

# susunan subset per citra untuk tiap slide
P1 = {"S1": ["T", "T", "E", "E"],
      "S2": ["T", "V", "V", "T"],
      "S3": ["T", "T", "E", "V"]}
P2 = {"S1": ["T", "T", "T", "T"],
      "S2": ["V", "V", "V", "V"],
      "S3": ["E", "E", "E", "E"]}

CMAP = {"T": TRAIN, "V": VAL, "E": TEST}
LBL = {"T": "latih", "V": "validasi", "E": "uji"}

fig, axes = plt.subplots(1, 2, figsize=(9.0, 3.9))

def draw(ax, data, title, color, caption, leak):
    ax.set_xlim(0, 10); ax.set_ylim(0, 5.6); ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.15, 0.25), 9.7, 4.5, boxstyle="round,pad=0.05",
                                linewidth=1.1, edgecolor=color, facecolor="white"))
    ax.text(5.0, 4.42, title, ha="center", va="center", fontsize=10.5,
            fontweight="bold", color=color)
    for k, (sname, cells) in enumerate(data.items()):
        sx = 0.75 + k * 2.95
        ax.add_patch(FancyBboxPatch((sx, 1.15), 2.45, 2.85, boxstyle="round,pad=0.04",
                                    linewidth=0.8, edgecolor=GREY, facecolor="#F7F7F7"))
        ax.text(sx + 1.22, 3.72, "slide " + sname, ha="center", va="center",
                fontsize=8.5, color=NAVY)
        for m, sub in enumerate(cells):
            cx = sx + 0.30 + (m % 2) * 1.05
            cy = 2.45 - (m // 2) * 0.95
            ax.add_patch(plt.Rectangle((cx, cy), 0.82, 0.72, facecolor=CMAP[sub],
                                       edgecolor="black", linewidth=0.5, alpha=0.92))
    ax.text(5.0, 0.62, caption, ha="center", va="center", fontsize=8.2, color=color)
    if leak:
        ax.text(9.2, 4.42, "bocor", ha="right", va="center", fontsize=8,
                color=TEST, style="italic", fontweight="bold")

draw(axes[0], P1, "P1 — pembagian tingkat citra", TEST,
     "citra dari satu slide tersebar ke latih, validasi, dan uji", True)
draw(axes[1], P2, "P2 — pembagian tingkat slide", "#1E6F3C",
     "seluruh citra satu slide berada pada subset yang sama", False)

handles = [plt.Rectangle((0, 0), 1, 1, facecolor=CMAP[k], edgecolor="black", linewidth=0.5)
           for k in ("T", "V", "E")]
axes[0].legend(handles, [LBL[k] for k in ("T", "V", "E")], loc="lower left",
               bbox_to_anchor=(0.01, -0.10), ncol=3, frameon=False, fontsize=8,
               handlelength=1.1, columnspacing=1.0)

fig.tight_layout(pad=0.3)
fig.savefig(OUT / "fig5_skema_kebocoran.png", dpi=400, bbox_inches="tight")
plt.close(fig)
print("OK: fig5_skema_kebocoran.png")
