"""
Draws the final system/network architecture figure (report Figure 1).
Run from the repository root:  python src/make_architecture.py
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, Circle

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "plots", "fig1_system_architecture.png")
INK, MUTED = "#1d1b22", "#5b5866"
C1, C2, C3, RED = "#5a2a6e", "#2f6fa8", "#2e8048", "#b3261e"

fig, ax = plt.subplots(figsize=(10, 6.2))
ax.set_xlim(-2, 50)
ax.set_ylim(-4.5, 31)
ax.set_aspect("equal")
ax.axis("off")

# floor and zones
ax.add_patch(Rectangle((0, 0), 28, 28, fill=False, lw=2, ec=INK))
ax.plot([14, 14], [0, 28], color=MUTED, lw=1.2, ls="--")
ax.plot([0, 28], [14, 14], color=MUTED, lw=1.2, ls="--")
for i, (x0, y0) in enumerate([(0, 14), (14, 14), (0, 0), (14, 0)], start=1):
    ax.text(x0 + 2.2, y0 + 12.5, "Zone %d" % i, fontsize=9, color=MUTED)
    # four ranging anchors at zone corners (inset)
    for ax_, ay_ in [(x0 + 1.2, y0 + 1.2), (x0 + 12.8, y0 + 1.2), (x0 + 1.2, y0 + 12.8), (x0 + 12.8, y0 + 12.8)]:
        ax.add_patch(Rectangle((ax_ - 0.45, ay_ - 0.45), 0.9, 0.9, fc=C2, ec="white", lw=0.5))
    # master anchor at zone centre (ceiling)
    ax.add_patch(Circle((x0 + 7, y0 + 7), 0.75, fc=C1, ec="white", lw=1))

# tag and ranging links in zone 3
tx, ty = 5.0, 5.5
for ax_, ay_ in [(1.2, 1.2), (12.8, 1.2), (1.2, 12.8), (12.8, 12.8)]:
    ax.plot([tx, ax_], [ty, ay_], color=C2, lw=0.9, ls=":")
ax.add_patch(Circle((tx, ty), 0.6, fc=C3, ec="white"))
ax.annotate("", xy=(11.5, 5.5), xytext=(tx + 0.7, ty), arrowprops=dict(arrowstyle="->", color=C3, lw=1.5))
ax.text(8.3, 5.9, "walking 1.2 m/s", fontsize=8, color=C3)

# Route A (LOS master anchor) vs Route B (obstructed)
ax.plot([tx, 7], [ty, 7], color=C1, lw=2)
ax.text(7.9, 8.2, "Route A (LOS, 12.97 dB)", fontsize=8, color=C1, bbox=dict(fc="white", ec="none", pad=0.6), zorder=5)
ax.add_patch(Rectangle((2.0, 9.0), 4.5, 0.6, fc="#888888", ec="none"))
ax.text(3.4, 9.9, "obstruction (10 dB)", fontsize=7.5, color=MUTED)
ax.plot([tx, 1.2], [ty, 12.8], color=RED, lw=1.6, ls="--")
ax.text(-1.8, 10.8, "Route B\n(NLOS)", fontsize=8, color=RED)

# handoff boundary note
ax.annotate("Handoff at 8.2 m\n(H = 3 dB)", xy=(15.2, 6.2), xytext=(16, 3.0), fontsize=8, color=INK,
            arrowprops=dict(arrowstyle="-", color=MUTED))

# backhaul: master anchors -> switch -> computer
sw = FancyBboxPatch((33, 12), 5, 4, boxstyle="round,pad=0.3", fc="#f4f0f7", ec=C1, lw=1.5)
pc = FancyBboxPatch((42, 12), 6, 4, boxstyle="round,pad=0.3", fc="#f4f0f7", ec=C1, lw=1.5)
ax.add_patch(sw); ax.add_patch(pc)
ax.text(35.5, 14, "LAN\nswitch", ha="center", va="center", fontsize=9)
ax.text(45, 14, "Localization\ncomputer\n(LS + UT-PSO)", ha="center", va="center", fontsize=8.5)
for (mx, my) in [(7, 21), (21, 21), (7, 7), (21, 7)]:
    ax.plot([mx, 33], [my, 14], color=MUTED, lw=0.8, ls=(0, (4, 3)), zorder=0)
ax.plot([38.3, 41.7], [14, 14], color=MUTED, lw=1.5)
ax.text(29.0, 19.5, "Ethernet 100 Mb/s\n(each master anchor)", fontsize=8, color=MUTED)
ax.text(42, 9.6, "1 position report/s\nend-to-end delay ≈ 335 ms", fontsize=8, color=INK)

# legend
ly = -2.6
items = [(C3, "o", "UWB tag (person)"), (C2, "s", "Ranging anchor (4 per zone)"),
         (C1, "o", "Master anchor (forwards reports)")]
for i, (c, mk, lab) in enumerate(items):
    ax.plot([1 + i * 14], [ly], marker=mk, color=c, ms=9, ls="none")
    ax.text(2 + i * 14, ly - 0.5, lab, fontsize=8.5, color=INK)
ax.text(0, 29.2, "28 m × 28 m floor, four 14 m × 14 m zones · UWB Channel 5, 110 kbps, 280 ms DS-TWR cycle",
        fontsize=9, color=INK)

fig.tight_layout()
fig.savefig(OUT, dpi=200)
print("Saved", OUT)
