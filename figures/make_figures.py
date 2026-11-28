"""Figures for the Data Descriptor. Run after build_oecd_7sector.py: python figures/make_figures.py"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "outputs"
SO = ["AGR", "MNG", "MNF", "SRV", "CST", "TRD", "TRN"]
GREY, ACCENT, INK = "#9aa3ad", "#c2410c", "#1f2933"   # neutral + one accent (Kazakhstan)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.edgecolor": "#6b7280", "axes.labelcolor": INK,
                     "xtick.color": INK, "ytick.color": INK, "savefig.dpi": 300})


def save(fig, name):
    for ext in ("png", "pdf"):
        fig.savefig(HERE / f"{name}.{ext}", bbox_inches="tight")
    plt.close(fig)


def fig1_workflow():
    fig, ax = plt.subplots(figsize=(7.2, 3.0)); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 4)
    boxes = [(0.1, 2.4, "OECD IOTs 2025\nTTL tables\n80 economies, 1995–2022\n50 industries"),
             (2.6, 2.4, "Aggregation\nZ̃ = 10⁻³ S Z Sᵀ\nS: 7 × 50, identical\nfor all economies"),
             (5.1, 2.4, "Outputs\n7 × 7 flows, technical\ncoefficients, row/column\ntotals, output, value added"),
             (7.6, 2.4, "Validation\nmissing / negative cells,\nbalance identities,\nSHA-256 checksums"),
             (0.1, 0.2, "OECD IOTs 2021\n66 economies, 1995–2018\n45 industries"),
             (2.6, 0.2, "Aggregation with the\nequivalent 45 → 7\nmapping"),
             (5.1, 0.2, "Edition comparison\n2021 vs 2025\n1584 country-years")]
    for x, y, t in boxes:
        ax.add_patch(FancyBboxPatch((x, y), 2.2, 1.45, boxstyle="round,pad=0.03,rounding_size=0.08",
                                    fc="#f3f4f6", ec="#6b7280", lw=0.8))
        ax.text(x + 1.1, y + 0.72, t, ha="center", va="center", fontsize=6.8, color=INK)
    arrows = [((2.3, 3.1), (2.6, 3.1)), ((4.8, 3.1), (5.1, 3.1)), ((7.3, 3.1), (7.6, 3.1)),
              ((2.3, 0.9), (2.6, 0.9)), ((4.8, 0.9), (5.1, 0.9)), ((6.2, 2.4), (6.2, 1.65))]
    for a, b in arrows:
        ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="-|>", color="#4b5563", lw=0.9))
    save(fig, "Figure_1_workflow")


def fig2_shares(p):
    q = p[p.Year == 2022].copy()
    q["share"] = 100 * q.Row_total_USD_bn / q.groupby("Country").Row_total_USD_bn.transform("sum")
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    data = [q[q.Sector_Code == s].share.values for s in SO]
    ax.boxplot(data, widths=0.5, showfliers=False, medianprops=dict(color=INK, lw=1.2),
               boxprops=dict(color="#6b7280"), whiskerprops=dict(color="#6b7280"), capprops=dict(color="#6b7280"))
    rng = np.random.default_rng(0)
    for k, s in enumerate(SO, 1):
        v = q[q.Sector_Code == s]
        ax.scatter(k + rng.uniform(-0.18, 0.18, len(v)), v.share, s=8, color=GREY, alpha=0.7, lw=0, zorder=2)
        kz = v[v.Country == "KAZ"].share
        ax.scatter([k], kz, s=36, marker="D", color=ACCENT, zorder=3, label="Kazakhstan" if k == 1 else None)
    ax.set_xticks(range(1, 8), SO); ax.set_ylabel("Share in total intermediate flows, %")
    ax.legend(frameon=False, loc="upper left"); ax.grid(axis="y", color="#e5e7eb", lw=0.6)
    save(fig, "Figure_2_sector_shares_2022")


def fig3_within(r):
    g = r.groupby("Year").within_sector_share
    med, lo, hi = 100 * g.median(), 100 * g.quantile(0.25), 100 * g.quantile(0.75)
    kz = 100 * r[r.Country == "KAZ"].set_index("Year").within_sector_share
    fig, ax = plt.subplots(figsize=(7.2, 3.0))
    ax.fill_between(med.index, lo, hi, color=GREY, alpha=0.35, lw=0, label="Interquartile range, 80 economies")
    ax.plot(med.index, med, color=INK, lw=1.6, label="Median, 80 economies")
    ax.plot(kz.index, kz, color=ACCENT, lw=1.6, ls="--", label="Kazakhstan")
    ax.set_ylabel("Within-sector share, %"); ax.set_xlim(1995, 2022)
    ax.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.12))
    ax.grid(axis="y", color="#e5e7eb", lw=0.6)
    save(fig, "Figure_3_within_sector_share")


def fig4_revisions(m):
    for a in ("Row_total", "Column_total"):
        m[f"{a}_sh21"] = m[f"{a}_2021_USD_bn"] / m.groupby(["Country", "Year"])[f"{a}_2021_USD_bn"].transform("sum")
        m[f"{a}_sh25"] = m[f"{a}_2025_USD_bn"] / m.groupby(["Country", "Year"])[f"{a}_2025_USD_bn"].transform("sum")
    c = (100 * (m.Row_total_sh25 - m.Row_total_sh21).abs()).groupby(m.Country).mean().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(7.2, 3.2))
    cols = [ACCENT if k == "KAZ" else GREY for k in c.index]
    ax.bar(range(len(c)), c.values, color=cols, width=0.75)
    ax.set_xticks(range(len(c)), c.index, rotation=90, fontsize=5.5)
    ax.axhline(c.median(), color=INK, lw=0.9, ls=":")
    ax.text(len(c) - 1, c.median() + 0.15, f"median {c.median():.1f} p.p.", ha="right", fontsize=7.5, color=INK)
    ax.set_ylabel("Mean absolute change in\nrow-total shares, p.p.")
    ax.grid(axis="y", color="#e5e7eb", lw=0.6)
    save(fig, "Figure_4_edition_revisions")


if __name__ == "__main__":
    p = pd.read_csv(OUT / "sector_panel.csv"); r = pd.read_csv(OUT / "validation_report.csv")
    fig1_workflow(); fig2_shares(p); fig3_within(r)
    cmp_file = OUT / "edition_comparison_2021_2025.csv"
    if cmp_file.exists():
        fig4_revisions(pd.read_csv(cmp_file))
    print("figures written to", HERE)
