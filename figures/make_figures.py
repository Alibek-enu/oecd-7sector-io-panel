"""Figures for the Data Descriptor. Run after build_oecd_7sector.py: python figures/make_figures.py

Every figure is drawn at its final printed width (the MDPI text width, 139 mm = 5.47 in),
so that no text is scaled down when the figure is placed in the manuscript; the smallest
text is 8 pt. Each figure is written as a vector PDF (for LaTeX) and as a 600-dpi PNG.
"""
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
GREY, ACCENT, INK, META = "#9aa3ad", "#c2410c", "#1f2933", "#4b5563"   # neutral + one accent (Kazakhstan)
WIDTH = 5.47          # MDPI text width, inches
BASE, SMALL = 9, 8    # font sizes: labels / annotations and ticks
# Palatino Linotype (Windows) to match the MDPI body text; TeX Gyre Pagella / P052 are metric-compatible clones
SERIF = ["Palatino Linotype", "TeX Gyre Pagella", "P052", "URW Palladio L", "DejaVu Serif"]
plt.rcParams.update({
    "font.family": "serif", "font.serif": SERIF, "mathtext.fontset": "custom",
    "mathtext.rm": "serif", "mathtext.it": "serif:italic", "mathtext.bf": "serif:bold",
    "font.size": BASE, "axes.labelsize": BASE, "axes.titlesize": BASE, "legend.fontsize": SMALL,
    "xtick.labelsize": SMALL, "ytick.labelsize": SMALL, "axes.spines.top": False,
    "axes.spines.right": False, "axes.edgecolor": "#6b7280", "axes.labelcolor": INK,
    "xtick.color": INK, "ytick.color": INK, "axes.linewidth": 0.7, "legend.frameon": False,
    "savefig.bbox": "standard"})


def save(fig, name):
    fig.savefig(HERE / f"{name}.pdf")
    fig.savefig(HERE / f"{name}.png", dpi=600)
    plt.close(fig)


def letter(ax, s, dx=-0.10, dy=1.04):
    ax.text(dx, dy, s, transform=ax.transAxes, fontsize=BASE + 1, weight="bold", va="bottom", ha="left")


def fig1_workflow():
    fig = plt.figure(figsize=(WIDTH, 3.05))
    ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off"); ax.set_xlim(0, 10.0); ax.set_ylim(0, 5.6)
    W, gap = 2.25, 0.26
    xs = [0.05 + i * (W + gap) for i in range(4)]
    top = [("Source, 2025 edition", "OECD IOTs (TTL)\n80 economies\n1995–2022\n50 industries"),
           ("Aggregation", r"$\tilde{Z} = 10^{-3}\,S\,Z\,S^{\top}$" "\none 7 × 50 matrix S\nfor all economies"),
           ("Dataset files", "7 × 7 matrices\nsector panel\naggregation bias\nmapping"),
           ("Validation", "missing and\nnegative cells\naccounting identities\nyear-on-year flags")]
    bottom = [("Source, 2021 edition", "OECD IOTs (TTL)\n66 economies\n1995–2018\n45 industries"),
              ("Aggregation", "45 → 7 mapping\n(Table A2)"),
              ("Edition comparison", "1584 country-years\nwith both editions")]
    yt, ht, yb, hb = 3.0, 2.5, 0.1, 2.1
    for row, y, h in ((top, yt, ht), (bottom, yb, hb)):
        for x, (title, body) in zip(xs, row):
            ax.add_patch(FancyBboxPatch((x, y), W, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                        fc="#f3f4f6", ec="#6b7280", lw=0.8))
            ax.text(x + W / 2, y + h - 0.18, title, ha="center", va="top", fontsize=BASE, weight="bold", color=INK)
            ax.text(x + W / 2, y + (h - 0.5) / 2, body, ha="center", va="center", fontsize=SMALL, color=INK,
                    linespacing=1.3)
    ym, yb2 = yt + ht / 2, yb + hb / 2
    for i in range(3):
        ax.annotate("", xy=(xs[i + 1], ym), xytext=(xs[i] + W, ym),
                    arrowprops=dict(arrowstyle="-|>", color=META, lw=0.9))
    for i in range(2):
        ax.annotate("", xy=(xs[i + 1], yb2), xytext=(xs[i] + W, yb2),
                    arrowprops=dict(arrowstyle="-|>", color=META, lw=0.9))
    xc = xs[2] + W / 2
    ax.annotate("", xy=(xc, yb + hb + 0.02), xytext=(xc, yt),
                arrowprops=dict(arrowstyle="-|>", color=META, lw=0.9))
    ax.text(xc + 0.12, (yt + yb + hb) / 2, "2025 results,\n1995–2018", fontsize=SMALL, color=META, va="center")
    save(fig, "Figure_1_workflow")


def fig2_shares(p):
    q = p[p.Year == 2022].copy()
    q["share"] = 100 * q.Row_total_USD_bn / q.groupby("Country").Row_total_USD_bn.transform("sum")
    fig, ax = plt.subplots(figsize=(WIDTH, 3.0))
    fig.subplots_adjust(left=0.10, right=0.99, top=0.97, bottom=0.10)
    data = [q[q.Sector_Code == s].share.values for s in SO]
    ax.boxplot(data, widths=0.5, showfliers=False, whis=1.5, medianprops=dict(color=INK, lw=1.2),
               boxprops=dict(color="#6b7280"), whiskerprops=dict(color="#6b7280"), capprops=dict(color="#6b7280"))
    rng = np.random.default_rng(0)
    for k, s in enumerate(SO, 1):
        v = q[q.Sector_Code == s].copy()
        v["xj"] = k + rng.uniform(-0.18, 0.18, len(v))
        ax.scatter(v.xj, v.share, s=7, color=GREY, alpha=0.75, lw=0, zorder=2)
        ax.scatter([k], v[v.Country == "KAZ"].share, s=30, marker="D", color=ACCENT, zorder=3,
                   label="Kazakhstan" if k == 1 else None)
        q1, q3 = np.percentile(v.share, [25, 75]); hi = q3 + 1.5 * (q3 - q1)
        out = v[v.share > hi].nlargest(2, "share").sort_values("share", ascending=False)
        last = None
        for _, o in out.iterrows():
            y = o.share if last is None or last - o.share > 4.5 else last - 4.5
            ax.annotate(o.Country, (o.xj, o.share), xytext=(k + 0.24, y), textcoords="data",
                        fontsize=SMALL, color=INK, va="center",
                        arrowprops=dict(arrowstyle="-", color="#9ca3af", lw=0.5, shrinkA=0, shrinkB=2))
            last = y
    ax.set_xticks(range(1, 8), SO); ax.set_xlim(0.5, 7.85)
    ax.set_ylabel("Share in intermediate sales, %"); ax.set_ylim(-2, 88)
    ax.legend(loc="upper left", handletextpad=0.3); ax.grid(axis="y", color="#e5e7eb", lw=0.6)
    save(fig, "Figure_2_sector_shares_2022")


def fig3_within(r):
    g = r.groupby("Year").within_sector_share
    med, lo, hi = 100 * g.median(), 100 * g.quantile(0.25), 100 * g.quantile(0.75)
    k = r[r.Country == "KAZ"].set_index("Year")
    kz = 100 * k.within_sector_share
    fl = kz[k.flag_within_share_jump == 1]
    fig, (a, b) = plt.subplots(2, 1, figsize=(WIDTH, 4.6), sharex=True, gridspec_kw=dict(height_ratios=[2.1, 1]))
    fig.subplots_adjust(left=0.10, right=0.99, top=0.88, bottom=0.08, hspace=0.22)
    a.fill_between(med.index, lo, hi, color=GREY, alpha=0.35, lw=0, label="Interquartile range, 80 economies")
    a.plot(med.index, med, color=INK, lw=1.5, label="Median, 80 economies")
    a.plot(kz.index, kz, color=ACCENT, lw=1.3, ls="--", marker="o", ms=3, label="Kazakhstan")
    a.scatter(fl.index, fl.values, s=80, facecolors="none", edgecolors=ACCENT, lw=1.1, zorder=4,
              label="Flagged jump (> 10 p.p.)")
    offsets = {2003: (0, -15), 2019: (-18, 6)}
    for yr, val in fl.items():
        a.annotate(str(yr), (yr, val), xytext=offsets.get(yr, (0, -15)), textcoords="offset points",
                   ha="center", fontsize=SMALL, color=ACCENT)
    a.set_ylabel("Within-sector share, %"); a.set_ylim(25, 53)
    a.legend(ncol=2, loc="lower center", bbox_to_anchor=(0.5, 1.02), columnspacing=1.2, handletextpad=0.4)
    a.grid(axis="y", color="#e5e7eb", lw=0.6); letter(a, "a", dx=-0.10, dy=0.97)
    # panel b: economies flagged in each year, all 80 economies
    f = r[r.Year > 1995].assign(any_flag=lambda d: (d.flag_within_share_jump + d.flag_sector_share_jump) > 0)
    n = f.groupby("Year").any_flag.sum()
    kzf = f[f.Country == "KAZ"].set_index("Year").any_flag.reindex(n.index, fill_value=False).astype(int)
    b.bar(n.index, n.values - kzf.values, width=0.7, color=GREY, label="Other economies")
    b.bar(n.index, kzf.values, bottom=n.values - kzf.values, width=0.7, color=ACCENT, label="Kazakhstan")
    b.set_ylabel("Economies\nflagged"); b.set_yticks(range(0, int(n.max()) + 1))
    b.legend(loc="upper left", ncol=2, handlelength=1.0, handletextpad=0.4, bbox_to_anchor=(0.0, 1.12))
    b.set_xlim(1994.5, 2022.5); b.grid(axis="y", color="#e5e7eb", lw=0.6); letter(b, "b", dx=-0.10, dy=0.93)
    save(fig, "Figure_3_within_sector_share")


def fig4_coefficients(m):
    q = m[m.Year == 2022]
    med = q.groupby(["From_Sector", "To_Sector"]).Tech_Coef.median().unstack().loc[SO, SO]
    kz = q[q.Country == "KAZ"].set_index(["From_Sector", "To_Sector"]).Tech_Coef.unstack().loc[SO, SO]
    vmax = 0.32
    fig, axs = plt.subplots(1, 2, figsize=(WIDTH, 3.05))
    fig.subplots_adjust(left=0.13, right=0.86, top=0.90, bottom=0.12, wspace=0.10)
    cax = fig.add_axes([0.875, 0.20, 0.018, 0.62])
    for ax, mat, title, lt in ((axs[0], med, "Median of 80 economies", "a"), (axs[1], kz, "Kazakhstan", "b")):
        im = ax.imshow(mat.values, cmap="Blues", vmin=0, vmax=vmax)
        for i in range(7):
            for j in range(7):
                v = mat.values[i, j]
                ax.text(j, i, f"{v:.2f}".lstrip("0") if v < 1 else f"{v:.2f}", ha="center", va="center",
                        fontsize=SMALL, color="white" if v > 0.17 else INK)
        ax.set_xticks(range(7), SO, rotation=90); ax.set_yticks(range(7), SO if lt == "a" else [])
        ax.tick_params(length=0)
        for s in ax.spines.values():
            s.set_visible(False)
        ax.text(0.0, 1.03, lt, transform=ax.transAxes, fontsize=BASE + 1, weight="bold", va="bottom")
        ax.text(0.07, 1.03, title, transform=ax.transAxes, fontsize=BASE, va="bottom")
    axs[0].set_ylabel("Supplying sector")
    fig.text(0.495, 0.005, "Using sector", ha="center", va="bottom", fontsize=BASE)
    cb = fig.colorbar(im, cax=cax); cb.outline.set_visible(False)
    cb.set_label("Technical coefficient", fontsize=SMALL)
    save(fig, "Figure_4_technical_coefficients_2022")


def fig5_revisions(m):
    for a in ("Row_total",):
        m[f"{a}_sh21"] = m[f"{a}_2021_USD_bn"] / m.groupby(["Country", "Year"])[f"{a}_2021_USD_bn"].transform("sum")
        m[f"{a}_sh25"] = m[f"{a}_2025_USD_bn"] / m.groupby(["Country", "Year"])[f"{a}_2025_USD_bn"].transform("sum")
    c = (100 * (m.Row_total_sh25 - m.Row_total_sh21).abs()).groupby(m.Country).mean().sort_values(ascending=False)
    half = int(np.ceil(len(c) / 2))
    parts = [c.iloc[:half], c.iloc[half:]]
    fig, axs = plt.subplots(1, 2, figsize=(WIDTH, 4.7), sharex=True)
    fig.subplots_adjust(left=0.07, right=0.99, top=0.99, bottom=0.10, wspace=0.18)
    xmax = np.ceil(c.max())
    for ax, part in zip(axs, parts):
        y = np.arange(len(part))
        ax.barh(y, part.values, color=[ACCENT if k == "KAZ" else GREY for k in part.index], height=0.72)
        ax.set_yticks(y, part.index); ax.set_ylim(half - 0.4, -0.6)
        ax.axvline(c.median(), color=INK, lw=0.9, ls=":")
        ax.set_xlim(0, xmax); ax.grid(axis="x", color="#e5e7eb", lw=0.6)
        ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0)
    axs[1].text(c.median() + 0.12, half - 1.5, f"median {c.median():.1f} p.p.", fontsize=SMALL, color=INK)
    fig.text(0.53, 0.01, "Mean absolute change in row-total sector shares, 2021 vs 2025 edition, p.p.",
             ha="center", va="bottom", fontsize=BASE)
    save(fig, "Figure_5_edition_revisions")


if __name__ == "__main__":
    p = pd.read_csv(OUT / "sector_panel.csv"); r = pd.read_csv(OUT / "validation_report.csv")
    m = pd.read_csv(OUT / "matrices_7x7_long.csv")
    fig1_workflow(); fig2_shares(p); fig3_within(r); fig4_coefficients(m)
    cmp_file = OUT / "edition_comparison_2021_2025.csv"
    if cmp_file.exists():
        fig5_revisions(pd.read_csv(cmp_file))
    print("figures written to", HERE)
