"""
Generates the three parameter-sweep plots used in Section V of the final report.
Run from the repository root:  python src/make_plots.py
Outputs PNG plots to plots/ and the swept data to results/ as CSV.
"""
import csv
import os
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import uwb_model as m

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLOTS = os.path.join(ROOT, "plots")
RESULTS = os.path.join(ROOT, "results")
os.makedirs(PLOTS, exist_ok=True)
os.makedirs(RESULTS, exist_ok=True)

INK, MUTED, GRID = "#1d1b22", "#5b5866", "#e3dee8"
C1, C2, C3, RED = "#5a2a6e", "#2f6fa8", "#2e8048", "#b3261e"
plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.8, "axes.spines.top": False,
    "axes.spines.right": False, "legend.frameon": False,
})


def save_csv(name, header, rows):
    with open(os.path.join(RESULTS, name), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


# ---------------------------------------------------------------------------
# Plot 1 - Link margin vs tag-anchor distance (Milestone 2)
# ---------------------------------------------------------------------------
d = np.linspace(1, 100, 400)
los = np.array([m.link_margin_db(x) for x in d])
nlos = np.array([m.link_margin_db(x, m.OBSTRUCTION_DB) for x in d])
nlos_sh = nlos - m.SHADOW_DB
d_max_nlos = m.D_BASE * 10 ** (m.link_margin_db(m.D_BASE, m.OBSTRUCTION_DB) / 20)
d_max_nlos_sh = m.D_BASE * 10 ** ((m.link_margin_db(m.D_BASE, m.OBSTRUCTION_DB) - m.SHADOW_DB) / 20)

fig, ax = plt.subplots(figsize=(7.2, 4.2))
ax.plot(d, los, color=C1, lw=2, label="LOS (free space)")
ax.plot(d, nlos, color=C2, lw=2, label="NLOS, 10 dB obstruction")
ax.plot(d, nlos_sh, color=C3, lw=2, ls="--", label="NLOS + 8 dB shadow margin")
ax.axhline(0, color=RED, lw=1.2)
ax.text(31, 0.8, "Sensitivity limit (0 dB, −102 dBm)", color=RED, ha="left", fontsize=9)
ax.axvline(m.D_BASE, color=MUTED, lw=1, ls=":")
ax.plot([m.D_BASE], [m.link_margin_db(m.D_BASE)], "o", color=C1)
ax.annotate("Base point: 20 m, 12.97 dB", (m.D_BASE, m.link_margin_db(m.D_BASE)),
            xytext=(28, 18), textcoords="data", fontsize=9, color=INK,
            arrowprops=dict(arrowstyle="-", color=MUTED))
ax.plot([d_max_nlos], [0], "o", color=C2)
ax.annotate("NLOS limit ≈ %.0f m" % d_max_nlos, (d_max_nlos, 0), xytext=(44, -7.2),
            fontsize=9, color=C2, arrowprops=dict(arrowstyle="-", color=C2))
ax.plot([d_max_nlos_sh], [0], "o", color=C3)
ax.annotate("NLOS + shadowing limit ≈ %.1f m" % d_max_nlos_sh, (d_max_nlos_sh, 0), xytext=(3, -17),
            fontsize=9, color=C3, arrowprops=dict(arrowstyle="-", color=C3))
ax.set_xlabel("Tag–anchor distance, d (m)")
ax.set_ylabel("Link margin, M_link (dB)")
ax.set_title("UWB link margin vs tag–anchor distance (Channel 5, P_T = −14.32 dBm)", fontsize=10, loc="left")
ax.set_xlim(0, 100)
ax.legend(loc="upper right")
fig.tight_layout()
fig.savefig(os.path.join(PLOTS, "plot1_link_margin_vs_distance.png"), dpi=200)
plt.close(fig)
save_csv("plot1_link_margin_vs_distance.csv", ["distance_m", "margin_LOS_dB", "margin_NLOS_dB", "margin_NLOS_shadow_dB"],
         [[round(a, 2), round(b, 2), round(c, 2), round(e, 2)] for a, b, c, e in zip(d[::10], los[::10], nlos[::10], nlos_sh[::10])])

# ---------------------------------------------------------------------------
# Plot 2 - Utilization vs number of tags (Milestones 3 and 5)
# ---------------------------------------------------------------------------
n = np.arange(1, 7)
cpu = np.array([100 * m.cpu_utilization(k) for k in n])
uwb = np.array([100 * m.uwb_utilization(k) for k in n])

fig, ax = plt.subplots(figsize=(7.2, 4.2))
ax.plot(n, cpu, "o-", color=C1, lw=2, label="Localization computer (1 core, 50 ms per record)")
ax.plot(n, uwb, "s-", color=C2, lw=2, label="UWB channel per zone (52.4 ms airtime per record)")
ax.axhline(70, color=RED, lw=1.2)
ax.text(1.05, 72, "70% planning limit", color=RED, fontsize=9)
ax.axhline(100, color=MUTED, lw=1, ls=":")
ax.text(2.0, 101.5, "100% (overload)", color=MUTED, fontsize=9)
ax.axvspan(3.5, 6.5, color=RED, alpha=0.06)
ax.text(5, 30, "Above the limit\nfrom 4 tags", color=RED, ha="center", fontsize=9)
ax.annotate("Operating point:\n1 tag, 17.9% / 18.7%", (1, cpu[0]), xytext=(1.25, 52), fontsize=9,
            arrowprops=dict(arrowstyle="-", color=MUTED))
ax.set_xlabel("Number of tracked tags, N")
ax.set_ylabel("Utilization (%)")
ax.set_title("Processing and UWB channel utilization vs number of tags", fontsize=10, loc="left")
ax.set_xticks(n)
ax.set_ylim(0, 135)
ax.set_xlim(0.8, 6.5)
ax.legend(loc="upper left")
fig.tight_layout()
fig.savefig(os.path.join(PLOTS, "plot2_utilization_vs_tags.png"), dpi=200)
plt.close(fig)
save_csv("plot2_utilization_vs_tags.csv", ["tags", "cpu_util_pct", "uwb_util_pct"],
         [[int(a), round(b, 1), round(c, 1)] for a, b, c in zip(n, cpu, uwb)])

# ---------------------------------------------------------------------------
# Plot 3 - Handoff position vs handoff margin (Milestone 5)
# ---------------------------------------------------------------------------
h = np.linspace(0, 10, 201)
x_ho = np.array([m.handoff_position(v) for v in h])
k = m.k_const()
ps_at = k - 20 * np.log10(x_ho)
x_th = 10 ** ((k - m.threshold_dbm()) / 20)

fig, ax1 = plt.subplots(figsize=(7.2, 4.2))
ax1.plot(h, x_ho, color=C1, lw=2, label="Handoff position, x (left axis)")
ax1.axhline(7.0, color=MUTED, lw=1, ls=":")
ax1.text(0.15, 6.75, "Zone boundary (7 m)", color=MUTED, ha="left", fontsize=9)
ax1.axhline(x_th, color=RED, lw=1.2)
ax1.text(0.1, x_th + 0.12, "Threshold rule (−84 dBm) hands off at 11.2 m", color=RED, fontsize=9)
ax1.plot([3], [m.handoff_position(3)], "o", color=C1)
ax1.annotate("Selected: H = 3 dB, x = 8.20 m", (3, m.handoff_position(3)), xytext=(3.6, 7.7), fontsize=9,
             arrowprops=dict(arrowstyle="-", color=MUTED))
ax1.set_xlabel("Handoff margin, H (dB)")
ax1.set_ylabel("Handoff position from serving anchor, x (m)")
ax1.set_ylim(6.5, 12)
ax2 = ax1.twinx()
ax2.plot(h, ps_at, color=C3, lw=1.8, ls="--", label="Serving RSS at handoff (right axis)")
ax2.set_ylabel("Serving RSS at handoff, P_s (dBm)", color=C3)
ax2.tick_params(axis="y", colors=C3)
ax2.spines["right"].set_visible(True)
ax2.grid(False)
ax2.set_ylim(-86, -78)
lines = ax1.get_lines()[:1] + ax2.get_lines()
ax1.legend(lines, [l.get_label() for l in lines], loc="lower right")
ax1.set_title("Handoff position and serving RSS vs handoff margin (anchors 14 m apart)", fontsize=10, loc="left")
fig.tight_layout()
fig.savefig(os.path.join(PLOTS, "plot3_handoff_vs_margin.png"), dpi=200)
plt.close(fig)
save_csv("plot3_handoff_vs_margin.csv", ["margin_dB", "handoff_x_m", "serving_rss_dBm"],
         [[round(a, 1), round(b, 2), round(c, 2)] for a, b, c in zip(h[::10], x_ho[::10], ps_at[::10])])

print("Saved plots to", PLOTS)
print("NLOS distance limit: %.1f m, with shadowing: %.1f m" % (d_max_nlos, d_max_nlos_sh))
for v in (0, 3, 6, 10):
    print("H = %d dB -> x = %.2f m, P_s = %.2f dBm" % (v, m.handoff_position(v), k - 20 * math.log10(m.handoff_position(v))))
