import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

OUT = Path(__file__).resolve().parent
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "DejaVu Serif"],
    "font.size": 8,
    "axes.linewidth": 0.6,
    "axes.labelsize": 8,
    "xtick.labelsize": 7,
    "ytick.labelsize": 7,
    "legend.fontsize": 7,
})

# ---------- Gambar 1: Macro-F1 per protokol ----------
labels = ["P1\n(image-level)", "P2\n(slide-group)", "P3\n(group CV)"]
cnn = [0.9394, 0.6055, 0.6024]
cnn_sd = [0.0305, 0.1983, 0.1325]
swin = [0.9798, 0.6376, 0.6198]
swin_sd = [0.0229, 0.1439, 0.0599]

x = np.arange(len(labels))
w = 0.36
fig, ax = plt.subplots(figsize=(3.4, 2.55))
b1 = ax.bar(x - w/2, cnn, w, yerr=cnn_sd, capsize=3, label="EfficientNet-B0",
            color="#4C72B0", edgecolor="black", linewidth=0.5,
            error_kw=dict(elinewidth=0.8, capthick=0.8))
b2 = ax.bar(x + w/2, swin, w, yerr=swin_sd, capsize=3, label="Swin-T",
            color="#DD8452", edgecolor="black", linewidth=0.5,
            error_kw=dict(elinewidth=0.8, capthick=0.8))
ax.set_ylabel("Macro-F1 (uji)")
ax.set_xticks(x); ax.set_xticklabels(labels)
ax.set_ylim(0, 1.12)
ax.set_yticks(np.arange(0, 1.01, 0.2))
ax.axhline(1.0, color="grey", lw=0.5, ls=":")
ax.grid(axis="y", lw=0.3, alpha=0.4)
ax.set_axisbelow(True)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.30), ncol=2,
          frameon=False, fontsize=6.5, handlelength=1.2, columnspacing=1.2)
for bars in (b1, b2):
    for r in bars:
        h = r.get_height()
        ax.text(r.get_x() + r.get_width()/2, h + 0.055, f"{h:.3f}",
                ha="center", va="bottom", fontsize=6)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.tight_layout(pad=0.3)
fig.savefig(OUT / "fig1_macro_f1_protokol.png", dpi=400, bbox_inches="tight")
plt.close(fig)

# ---------- Gambar 2: forest plot selisih ----------
p1 = [(0.0549, -0.0002, 0.1232), (0.0654, 0.0145, 0.1275), (0.0450, -0.0052, 0.1014),
      (0.0104, -0.0271, 0.0656), (0.0267, 0.0000, 0.1000)]
p2 = [(-0.0150, -0.0318, -0.0090), (0.0093, -0.0014, 0.0527), (0.0043, -0.0332, 0.0390),
      (0.1539, 0.1421, 0.1623), (0.0081, -0.0149, 0.0363)]
p2t = [(-0.1513, -0.2904, -0.0653), (-0.1909, -0.1922, -0.1651), (-0.2793, -0.3742, -0.1721),
       (0.0179, -0.0115, 0.0348), (-0.0499, -0.0630, -0.0341)]

fig, ax = plt.subplots(figsize=(3.4, 2.5))
rows = []
y = 0
for i, (e, lo, hi) in enumerate(reversed(p2t)):
    rows.append(("P2 tuned", y, e, lo, hi, "#8C8C8C", "D"))
    y += 1
y += 0.6
for i, (e, lo, hi) in enumerate(reversed(p2)):
    rows.append(("P2 fixed", y, e, lo, hi, "#DD8452", "o"))
    y += 1
y += 0.6
for i, (e, lo, hi) in enumerate(reversed(p1)):
    rows.append(("P1 fixed", y, e, lo, hi, "#4C72B0", "s"))
    y += 1

for _, yy, e, lo, hi, c, mk in rows:
    ax.plot([lo, hi], [yy, yy], color=c, lw=1.1, solid_capstyle="butt")
    ax.plot(e, yy, marker=mk, color=c, ms=3.4, mec="black", mew=0.4, ls="none")
ax.axvline(0, color="black", lw=0.7)
ax.set_yticks([])
ax.set_xlabel("Δ Macro-F1 (Swin-T − EfficientNet-B0)")
ax.set_xlim(-0.55, 0.20)
ax.set_xticks(np.arange(-0.4, 0.21, 0.1))
ax.grid(axis="x", lw=0.3, alpha=0.4)
ax.set_axisbelow(True)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)

ytxt = {}
for name, yy, *_ in rows:
    ytxt.setdefault(name, []).append(yy)
for name, ys in ytxt.items():
    ax.text(-0.545, np.mean(ys), name, ha="left", va="center", fontsize=6.5, style="italic")
ax.set_ylim(-0.8, y + 0.3)
fig.tight_layout(pad=0.3)
fig.savefig(OUT / "fig2_selisih_ci.png", dpi=400, bbox_inches="tight")
plt.close(fig)

# ---------- Gambar 4: recall per kelas (versi kolom jurnal) ----------
recall = {
    "P1": {"EfficientNet-B0": [0.996, 1.000, 0.952, 0.745],
           "Swin-T": [1.000, 1.000, 0.968, 0.945]},
    "P2": {"EfficientNet-B0": [0.993, 0.671, 0.650, 0.273],
           "Swin-T": [1.000, 0.699, 0.804, 0.182]},
    "P3": {"EfficientNet-B0": [0.993, 0.627, 0.656, 0.170],
           "Swin-T": [0.992, 0.689, 0.748, 0.124]},
}
short = ["N", "L", "H", "S"]
subs = {"P1": "citra", "P2": "slide-group", "P3": "group CV"}

fig, axes = plt.subplots(1, 3, figsize=(3.35, 2.0), sharey=True)
x = np.arange(4)
w = 0.38
for ax, proto in zip(axes, ["P1", "P2", "P3"]):
    ax.bar(x - w / 2, recall[proto]["EfficientNet-B0"], w, label="EfficientNet-B0",
           color="#4C72B0", edgecolor="black", linewidth=0.4)
    ax.bar(x + w / 2, recall[proto]["Swin-T"], w, label="Swin-T",
           color="#DD8452", edgecolor="black", linewidth=0.4)
    ax.set_xticks(x)
    ax.set_xticklabels(short, fontsize=6.5)
    ax.set_title("%s\n%s" % (proto, subs[proto]), fontsize=6.2, color="#0E2841", pad=3)
    ax.set_ylim(0, 1.05)
    ax.set_yticks(np.arange(0, 1.01, 0.25))
    ax.tick_params(axis="y", labelsize=6, length=2)
    ax.grid(axis="y", lw=0.3, alpha=0.4)
    ax.set_axisbelow(True)
    ax.axvspan(2.55, 3.45, color="#B03A2E", alpha=0.08, zorder=0)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
axes[0].set_ylabel("Recall", fontsize=6.5, labelpad=1)
handles, labs = axes[0].get_legend_handles_labels()
fig.legend(handles, labs, loc="lower center", ncol=2, frameon=False,
           fontsize=6.2, handlelength=1.2, columnspacing=1.2,
           bbox_to_anchor=(0.5, -0.02))
fig.tight_layout(pad=0.25, rect=(0, 0.09, 1, 1))
fig.savefig(OUT / "fig4_recall_per_kelas.png", dpi=500, bbox_inches="tight")
plt.close(fig)

print("OK:", [p.name for p in OUT.iterdir()])
