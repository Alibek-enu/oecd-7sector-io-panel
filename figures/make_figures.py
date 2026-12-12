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
# Palatino Linotype (Windows) to match the MDPI body text; TeX Gyre Pagella / P052 are metric-compatible Palatino clones
SERIF = ["Palatino Linotype", "TeX Gyre Pagella", "P052", "URW Palladio L", "DejaVu Serif"]
plt.rcParams.update({"font.family": "serif", "font.serif": SERIF, "mathtext.fontset": "custom",
                     "mathtext.rm": "serif", "mathtext.it": "serif:italic", "mathtext.bf": "serif:bold",
                     "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.edgecolor": "#6b7280", "axes.labelcolor": INK,
                     "xtick.color": INK, "ytick.color": INK, "savefig.dpi": 300})


def save(fig, name):
    for ext in ("png", "pdf"):
        fig.savefig(HERE / f"{name}.{ext}", bbox_inches="tight")
    plt.close(fig)


def fig1_workflow():
    fig, ax = plt.subplots(figsize=(7.4, 4.0)); ax.axis("off"); ax.set_xlim(0, 10.4); ax.set_ylim(0, 5.2)
    W, H = 2.35, 2.05
    top = [(0.05, "Source (2025 edition)", "OECD IOTs, TTL tables\n80 economies, 1995–2022\n50 industries\nUSD million, current prices"),
           (2.70, "Aggregation", r"$\tilde{Z} = 10^{-3}\,S\,Z\,S^{\top}$" "\nS: 7 × 50 matrix,\nidentical for all\neconomies and years"),
           (5.35, "Outputs", "matrices_7x7_long.csv\nsector_panel.csv\naggregation_bias.csv\nsector_mapping_50to7.csv"),
           (8.00, "Validation", "missing / negative cells\nsector-level identities\nyear-on-year jump flags\nSHA-256 checksums")]
    bottom = [(0.05, "Source (2021 edition)", "OECD IOTs, TTL tables\n66 economies, 1995–2018\n45 industries"),
              (2.70, "Aggregation", "equivalent 45 → 7\nmapping (Table A2)"),
              (5.35, "Edition comparison", "edition_comparison_\n2021_2025.csv\n1584 country-years")]
    for row, y, h in ((top, 2.95, H), (bottom, 0.15, 1.75)):
        for x, title, body in row:
            ax.add_patch(FancyBboxPatch((x, y), W, h, boxstyle="round,pad=0.03,rounding_size=0.08",
                                        fc="#f3f4f6", ec="#6b7280", lw=0.8))
            ax.text(x + W / 2, y + h - 0.22, title, ha="center", va="top", fontsize=7.6, weight="bold", color=INK)
            ax.text(x + W / 2, y + (h - 0.45) / 2, body, ha="center", va="center", fontsize=6.6, color=INK,
                    linespacing=1.35)
    ym, yb = 2.95 + H / 2, 0.15 + 1.75 / 2
    arrows = [((2.43, ym), (2.70, ym)), ((5.08, ym), (5.35, ym)), ((7.73, ym), (8.00, ym)),
              ((2.43, yb), (2.70, yb)), ((5.08, yb), (5.35, yb)), ((6.52, 2.95), (6.52, 1.93))]
    for a, b in arrows:
        ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="-|>", color="#4b5563", lw=0.9))
    ax.text(6.62, 2.44, "2025 results,\n1995–2018", fontsize=6.2, color="#4b5563", va="center")
    save(fig, "Figure_1_workflow")


def fig2_shares(p):
    q = p[p.Year == 2022].copy()
    q["share"] = 100 * q.Row_total_USD_bn / q.groupby("Country").Row_total_USD_bn.transform("sum")
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    data = [q[q.Sector_Code == s].share.values for s in SO]
    ax.boxplot(data, widths=0.5, showfliers=False, whis=1.5, medianprops=dict(color=INK, lw=1.2),
               boxprops=dict(color="#6b7280"), whiskerprops=dict(color="#6b7280"), capprops=dict(color="#6b7280"))
    rng = np.random.default_rng(0)
    for k, s in enumerate(SO, 1):
        v = q[q.Sector_Code == s].copy()
        v["xj"] = k + rng.uniform(-0.18, 0.18, len(v))
        ax.scatter(v.xj, v.share, s=8, color=GREY, alpha=0.7, lw=0, zorder=2)
        kz = v[v.Country == "KAZ"].share
        ax.scatter([k], kz, s=36, marker="D", color=ACCENT, zorder=3, label="Kazakhstan" if k == 1 else None)
        q1, q3 = np.percentile(v.share, [25, 75]); hi = q3 + 1.5 * (q3 - q1)
        out = v[v.share > hi].nlargest(3, "share")       # label up to three economies above the upper whisker
        last = None
        for _, o in out.iterrows():
            dy = -8 if (last is not None and last - o.share < 2.5) else 0   # avoid overlapping labels
            ax.annotate(o.Country, (o.xj, o.share), xytext=(5, dy), textcoords="offset points",
                        fontsize=6.3, color=INK, va="center")
            last = o.share if dy == 0 else last - 10
    ax.set_xticks(range(1, 8), SO); ax.set_ylabel("Share in total intermediate sales, %")
    ax.legend(frameon=False, loc="upper left"); ax.grid(axis="y", color="#e5e7eb", lw=0.6)
    save(fig, "Figure_2_sector_shares_2022")


def fig3_within(r):
    g = r.groupby("Year").within_sector_share
    med, lo, hi = 100 * g.median(), 100 * g.quantile(0.25), 100 * g.quantile(0.75)
    k = r[r.Country == "KAZ"].set_index("Year")
    kz = 100 * k.within_sector_share
    fl = kz[k.flag_within_share_jump == 1]
    fig, ax = plt.subplots(figsize=(7.2, 3.3))
    ax.fill_between(med.index, lo, hi, color=GREY, alpha=0.35, lw=0, label="Interquartile range, 80 economies")
    ax.plot(med.index, med, color=INK, lw=1.6, label="Median, 80 economies")
    ax.plot(kz.index, kz, color=ACCENT, lw=1.4, ls="--", marker="o", ms=3, label="Kazakhstan")
    ax.scatter(fl.index, fl.values, s=90, facecolors="none", edgecolors=ACCENT, lw=1.1, zorder=4,
               label="Flagged year-on-year jump (> 10 p.p.)")
    for yr, val in fl.items():
        ax.annotate(str(yr), (yr, val), xytext=(0, 9), textcoords="offset points", ha="center", fontsize=6.8, color=ACCENT)
    ax.set_ylabel("Within-sector share, %"); ax.set_xlim(1994.5, 2022.5)
    ax.legend(frameon=False, ncol=2, loc="upper center", bbox_to_anchor=(0.5, 1.22), fontsize=7.5)
    ax.grid(axis="y", color="#e5e7eb", lw=0.6)
    save(fig, "Figure_3_within_sector_share")


def fig4_revisions(m):
    for a in ("Row_total", "Column_total"):
        m[f"{a}_sh21"] = m[f"{a}_2021_USD_bn"] / m.groupby(["Country", "Year"])[f"{a}_2021_USD_bn"].transform("sum")
        m[f"{a}_sh25"] = m[f"{a}_2025_USD_bn"] / m.groupby(["Country", "Year"])[f"{a}_2025_USD_bn"].transform("sum")
    c = (100 * (m.Row_total_sh25 - m.Row_total_sh21).abs()).groupby(m.Country).mean().sort_values()
    fig, ax = plt.subplots(figsize=(7.2, 8.6))
    cols = [ACCENT if k == "KAZ" else GREY for k in c.index]
    ax.barh(range(len(c)), c.values, color=cols, height=0.72)
    ax.set_yticks(range(len(c)), c.index, fontsize=6.6)
    ax.set_ylim(-0.7, len(c) - 0.3)
    ax.axvline(c.median(), color=INK, lw=0.9, ls=":")
    ax.text(c.median() + 0.08, 1.0, f"median {c.median():.1f} p.p.", fontsize=7.5, color=INK)
    ax.set_xlabel("Mean absolute change in row-total sector shares, 2021 vs 2025 edition, p.p.")
    ax.grid(axis="x", color="#e5e7eb", lw=0.6)
    ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0)
    save(fig, "Figure_4_edition_revisions")


if __name__ == "__main__":
    p = pd.read_csv(OUT / "sector_panel.csv"); r = pd.read_csv(OUT / "validation_report.csv")
    fig1_workflow(); fig2_shares(p); fig3_within(r)
    cmp_file = OUT / "edition_comparison_2021_2025.csv"
    if cmp_file.exists():
        fig4_revisions(pd.read_csv(cmp_file))
    print("figures written to", HERE)
