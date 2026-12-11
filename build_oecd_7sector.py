"""Universal seven-sector aggregation of the OECD harmonised national Input-Output Tables (TTL, 2025 edition).

Input : IOTs_TTL.zip  (files <ISO3><YEAR>ttl.csv; 50 industries; USD million, current prices;
        rows = supplying industry TTL_* plus IMP_OTHER, TXS_INT_FNL, TTL_INT_FNL, VALU, ..., OUTPUT;
        columns = using industry plus final-demand columns and TOTAL)
Output: outputs/sector_mapping_50to7.csv, outputs/matrices_7x7_long.csv, outputs/sector_panel.csv,
        outputs/validation_report.csv, outputs/aggregation_bias.csv, outputs/SHA256SUMS.txt

With S the 7 x 50 aggregation matrix and Z the 50 x 50 intermediate block:
    Zt   = 1e-3 * S Z S^T                (USD billion)
    Row_total = Zt 1 (intermediate sales of the sector, row sums), Column_total = 1^T Zt (intermediate purchases of
    the sector, column sums); within-sector flows (diagonal) included.
    A    = Zt diag(x)^-1, x = sector output (technical coefficients)
Validation (outputs/validation_report.csv): construction checks (mapping, row/column totals) and error-detection
checks: sector-level accounting identities relative to each sector's own output, and year-on-year flags for jumps in
the within-sector share and in sector shares of total intermediate sales (threshold JUMP_PP percentage points).
Aggregation bias (outputs/aggregation_bias.csv): output multipliers (column sums of the Leontief inverse) computed
from the 7 x 7 coefficients and from the 50 x 50 coefficients (aggregated to sectors with output weights).
Edition comparison (optional): if the folder "Data Base OECD 45" with the OECD IOTs 2021 edition workbooks
(<ISO3> <Name>.xlsx, one sheet per year, 45 x 45 TTL block) is present, the 2021 tables are aggregated with the
equivalent 45-industry mapping and merged with the 2025 results for 1995-2018:
        outputs/edition_comparison_2021_2025.csv  (requires openpyxl)

Usage: python build_oecd_7sector.py [path/to/IOTs_TTL.zip] [--no-compare]
"""
import hashlib, io, sys, zipfile
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
SRC = Path(ARGS[0]) if ARGS else ROOT / "IOTs_TTL.zip"
DIR21 = ROOT / "Data Base OECD 45"
OUT = ROOT / "outputs"
SECTOR_ORDER = ["AGR", "MNG", "MNF", "SRV", "CST", "TRD", "TRN"]
SECTOR_NAME = {"AGR": "Agriculture", "MNG": "Mining", "MNF": "Manufacturing", "SRV": "Services",
               "CST": "Construction", "TRD": "Trade", "TRN": "Transportation"}
MAPPING = {
    "AGR": ["A01", "A02", "A03"],
    "MNG": ["B05", "B06", "B07", "B08", "B09"],
    "MNF": ["C10T12", "C13T15", "C16", "C17_18", "C19", "C20", "C21", "C22", "C23", "C24A", "C24B", "C25",
            "C26", "C27", "C28", "C29", "C301", "C302T309", "C31T33"],
    "SRV": ["D", "E", "I", "J58T60", "J61", "J62_63", "K", "L", "M", "N", "O", "P", "Q", "R", "S", "T"],
    "CST": ["F"],
    "TRD": ["G"],
    "TRN": ["H49", "H50", "H51", "H52", "H53"],
}
FD = ["HFCE", "NPISH", "GGFC", "GFCF", "INVNT", "DPABR", "CONS_NONRES", "EXPO", "IMPO"]
JUMP_PP = 10.0  # year-on-year change (percentage points) above which a country-year is flagged


def output_multipliers(Z, x):
    """Column sums of the Leontief inverse (I - A)^-1 with A = Z diag(x)^-1; columns with x <= 0 are set to zero."""
    with np.errstate(divide="ignore", invalid="ignore"):
        A = np.where(x > 0, Z / np.where(x > 0, x, 1.0), 0.0)
    L = np.linalg.solve(np.eye(len(x)) - A, np.eye(len(x)))
    return L.sum(axis=0)


def aggregation_matrix(codes):
    s = np.zeros((len(SECTOR_ORDER), len(codes)))
    for k, sec in enumerate(SECTOR_ORDER):
        for c in MAPPING[sec]:
            s[k, codes.index(c)] = 1.0
    assert np.all(s.sum(axis=0) == 1), "each industry must belong to exactly one sector"
    return s

MAPPING_45 = {
    "AGR": ["01T02", "03"], "MNG": ["05T06", "07T08", "09"],
    "MNF": ["10T12", "13T15", "16", "17T18", "19", "20", "21", "22", "23", "24", "25", "26", "27", "28", "29", "30", "31T33"],
    "SRV": ["35", "36T39", "55T56", "58T60", "61", "62T63", "64T66", "68", "69T75", "77T82", "84", "85", "86T88",
            "90T93", "94T96", "97T98"],
    "CST": ["41T43"], "TRD": ["45T47"], "TRN": ["49", "50", "51", "52", "53"],
}
ORDER_45 = ["01T02", "03", "05T06", "07T08", "09", "10T12", "13T15", "16", "17T18", "19", "20", "21", "22", "23", "24",
            "25", "26", "27", "28", "29", "30", "31T33", "35", "36T39", "41T43", "45T47", "49", "50", "51", "52", "53",
            "55T56", "58T60", "61", "62T63", "64T66", "68", "69T75", "77T82", "84", "85", "86T88", "90T93", "94T96", "97T98"]


def read_2021_sheet(rows):
    """Return the 45 x 45 TTL block (rows/columns in ORDER_45) and a note, or (None, note) if no table.
    Columns are located by position from the D01T02 header cell; header cells that are not D-codes are tolerated."""
    hdr = [r for r in rows if any(str(x).startswith("D01T02") for x in r if x)]
    if not hdr:
        return None, "no table in sheet"
    hdr = hdr[0]
    j0 = [j for j, x in enumerate(hdr) if x and str(x).startswith("D01T02")][0]
    head = [str(hdr[j0 + k]).split(":")[0] for k in range(45)]
    bad = [(c, h) for c, h in zip(ORDER_45, head) if h != "D" + c]
    assert all(not h.startswith("D") for _, h in bad), bad  # a different D-code would mean a shifted column
    R = {str(r[0]).split(":")[0][4:]: r for r in rows if r[0] and str(r[0]).startswith("TTL_")}
    assert all(c in R for c in ORDER_45)
    blanks = sum(R[i][j0 + k] is None for i in ORDER_45 for k in range(45))
    Z = np.array([[float(R[i][j0 + k] or 0) for k in range(45)] for i in ORDER_45])
    note = "; ".join([f"header D{c} replaced by {h}" for c, h in bad] + ([f"{blanks} blank cells set to 0"] if blanks else []))
    return Z, note


def compare_editions():
    import glob
    import openpyxl
    S45 = np.zeros((7, 45))
    for k, sec in enumerate(SECTOR_ORDER):
        for c in MAPPING_45[sec]:
            S45[k, ORDER_45.index(c)] = 1.0
    assert np.all(S45.sum(axis=0) == 1)
    rows = []
    for f in sorted(q for q in glob.glob(str(DIR21 / "*")) if q.lower().endswith((".xlsx", ".xlsm"))):
        iso = Path(f).name[:3]
        wb = openpyxl.load_workbook(f, read_only=True, data_only=True)
        for sh in wb.sheetnames:
            if not (sh.isdigit() and 1995 <= int(sh) <= 2018):
                continue  # auxiliary sheets (e.g. user-added) are ignored
            Z, note = read_2021_sheet(list(wb[sh].iter_rows(max_row=80, max_col=60, values_only=True)))
            if Z is None:
                print(f"  {iso} {sh}: {note}")
                continue
            Zt = 1e-3 * S45 @ Z @ S45.T
            for k, sec in enumerate(SECTOR_ORDER):
                rows.append((iso, int(sh), sec, Zt[k].sum(), Zt[:, k].sum(), Zt[k, k], note))
            if note:
                print(f"  {iso} {sh}: {note}")
        print(iso, flush=True)
    e21 = pd.DataFrame(rows, columns=["Country", "Year", "Sector_Code", "Row_total_2021_USD_bn", "Column_total_2021_USD_bn",
                                      "Within_2021_USD_bn", "Note_2021"])
    p25 = pd.read_csv(OUT / "sector_panel.csv").rename(columns={
        "Row_total_USD_bn": "Row_total_2025_USD_bn", "Column_total_USD_bn": "Column_total_2025_USD_bn", "Within_sector_USD_bn": "Within_2025_USD_bn"})
    m = e21.merge(p25[["Country", "Year", "Sector_Code", "Row_total_2025_USD_bn", "Column_total_2025_USD_bn", "Within_2025_USD_bn"]],
                  on=["Country", "Year", "Sector_Code"], how="left")
    m.to_csv(OUT / "edition_comparison_2021_2025.csv", index=False, float_format="%.6f")
    # summary printed for Table 10
    t = m.groupby(["Country", "Year"])[["Row_total_2021_USD_bn", "Row_total_2025_USD_bn"]].sum()
    t["rev"] = 100 * (t.Row_total_2025_USD_bn / t.Row_total_2021_USD_bn - 1).abs()
    for a in ("Row_total", "Column_total"):
        m[f"{a}_sh21"] = m[f"{a}_2021_USD_bn"] / m.groupby(["Country", "Year"])[f"{a}_2021_USD_bn"].transform("sum")
        m[f"{a}_sh25"] = m[f"{a}_2025_USD_bn"] / m.groupby(["Country", "Year"])[f"{a}_2025_USD_bn"].transform("sum")
    c = pd.DataFrame({
        "tot_rev_median_pct": t.groupby("Country").rev.median(),
        "tot_rev_max_pct": t.groupby("Country").rev.max(),
        "row_share_change_pp": (100 * (m.Row_total_sh25 - m.Row_total_sh21).abs()).groupby(m.Country).mean(),
        "column_share_change_pp": (100 * (m.Column_total_sh25 - m.Column_total_sh21).abs()).groupby(m.Country).mean(),
        "row_corr_median": m.groupby(["Country", "Sector_Code"])[["Row_total_2021_USD_bn", "Row_total_2025_USD_bn"]]
        .apply(lambda d: d.corr().iloc[0, 1]).groupby("Country").median(),
    })
    print(f"edition comparison: {m.Country.nunique()} economies, {len(m) // 7} country-years")
    print(c.describe(percentiles=[0.25, 0.5, 0.75]).round(3).to_string())
    if "KAZ" in c.index:
        print("KAZ:", c.loc["KAZ"].round(3).to_dict())


def main():
    OUT.mkdir(exist_ok=True)
    z = zipfile.ZipFile(SRC)
    mats, panel, report, bias = [], [], [], []
    S = None
    for name in sorted(z.namelist()):
        iso, year = name[:3], int(name[3:7])
        df = pd.read_csv(io.BytesIO(z.read(name)), index_col=0)
        ind = [c for c in df.columns if c not in FD + ["TOTAL"]]
        rows = ["TTL_" + c for c in ind]
        if S is None:
            S = aggregation_matrix(ind)
            codes = ind
        assert ind == codes and len(ind) == 50, name
        Z = df.loc[rows, ind].to_numpy(float)
        g = lambda r: df.loc[r, ind].to_numpy(float)
        x, va, tx, im = S @ g("OUTPUT"), S @ g("VALU"), S @ g("TXS_INT_FNL"), S @ g("IMP_OTHER")
        Zt = 1e-3 * S @ Z @ S.T
        rtot, ctot = Zt.sum(1), Zt.sum(0)
        with np.errstate(divide="ignore", invalid="ignore"):
            A = np.where(x > 0, Zt / (1e-3 * x), np.nan)
        for i, a in enumerate(SECTOR_ORDER):
            for j, b in enumerate(SECTOR_ORDER):
                mats.append((iso, year, a, b, Zt[i, j], A[i, j]))
            panel.append((iso, year, a, rtot[i], ctot[i], Zt[i, i], 1e-3 * x[i], 1e-3 * va[i], 1e-3 * tx[i], 1e-3 * im[i]))
        tot_out = g("OUTPUT").sum()
        # sector-level identities: absolute industry deviations summed within each sector, relative to sector output
        col_dev = np.abs(Z.sum(0) + g("IMP_OTHER") + g("TXS_INT_FNL") + g("VALU") - g("OUTPUT"))
        row_dev = np.abs(df.loc[rows, "TOTAL"].to_numpy(float) - g("OUTPUT"))
        with np.errstate(divide="ignore", invalid="ignore"):
            col_sec = np.where(x > 0, (S @ col_dev) / x, np.nan)
            row_sec = np.where(x > 0, (S @ row_dev) / x, np.nan)
        # aggregation bias of output multipliers
        x50 = g("OUTPUT")
        m50 = output_multipliers(Z, x50)
        with np.errstate(divide="ignore", invalid="ignore"):
            m50_agg = np.where(x > 0, (S @ (m50 * x50)) / x, np.nan)
        m7 = output_multipliers(S @ Z @ S.T, x)
        for i, a in enumerate(SECTOR_ORDER):
            bias.append((iso, year, a, m7[i], m50_agg[i], 100 * (m7[i] / m50_agg[i] - 1) if x[i] > 0 else np.nan))
        report.append(dict(
            Country=iso, Year=year,
            nan_cells=int(df.isna().sum().sum()), negative_Z_cells=int((Z < 0).sum()),
            zero_Z_share=float((Z == 0).mean()),
            within_sector_share=float(np.trace(Zt) / Zt.sum()),
            row_column_total_gap=float(abs(rtot.sum() - ctot.sum())),
            col_identity_rel=float(np.abs(Z.sum(0) + g("IMP_OTHER") + g("TXS_INT_FNL") + g("VALU") - g("OUTPUT")).sum() / tot_out),
            row_total_vs_output_rel=float(np.abs(df.loc[rows, "TOTAL"].to_numpy(float) - g("OUTPUT")).sum() / tot_out),
            col_identity_sector_max_rel=float(np.nanmax(col_sec)),
            row_total_vs_output_sector_max_rel=float(np.nanmax(row_sec)),
            zero_output_sectors=int((x <= 0).sum()),
            **{f"row_share_{a}": float(rtot[i] / rtot.sum()) for i, a in enumerate(SECTOR_ORDER)},
        ))
    pd.DataFrame([(s, SECTOR_NAME[s], c) for s in SECTOR_ORDER for c in MAPPING[s]],
                 columns=["Sector_Code", "Sector_Name", "OECD_Industry"]).to_csv(OUT / "sector_mapping_50to7.csv", index=False)
    pd.DataFrame(mats, columns=["Country", "Year", "From_Sector", "To_Sector", "Flow_USD_bn", "Tech_Coef"]).to_csv(
        OUT / "matrices_7x7_long.csv", index=False, float_format="%.6f")
    pd.DataFrame(panel, columns=["Country", "Year", "Sector_Code", "Row_total_USD_bn", "Column_total_USD_bn", "Within_sector_USD_bn",
                                 "Output_USD_bn", "Value_added_USD_bn", "Taxes_on_intermediates_USD_bn",
                                 "Other_imports_USD_bn"]).to_csv(OUT / "sector_panel.csv", index=False, float_format="%.6f")
    rep = pd.DataFrame(report).sort_values(["Country", "Year"]).reset_index(drop=True)
    share_cols = [f"row_share_{a}" for a in SECTOR_ORDER]
    prev = rep.groupby("Country")[["within_sector_share"] + share_cols].shift(1)
    rep["within_share_change_pp"] = 100 * (rep.within_sector_share - prev.within_sector_share).abs()
    rep["max_sector_share_change_pp"] = 100 * (rep[share_cols] - prev[share_cols]).abs().max(axis=1, skipna=False)
    rep["flag_within_share_jump"] = (rep.within_share_change_pp > JUMP_PP).astype(int)
    rep["flag_sector_share_jump"] = (rep.max_sector_share_change_pp > JUMP_PP).astype(int)
    rep.drop(columns=share_cols).to_csv(OUT / "validation_report.csv", index=False)
    pd.DataFrame(bias, columns=["Country", "Year", "Sector_Code", "Multiplier_7x7", "Multiplier_50x50_weighted",
                                "Aggregation_bias_pct"]).to_csv(OUT / "aggregation_bias.csv", index=False, float_format="%.6f")
    print(f"flags: within-share jumps {rep.flag_within_share_jump.sum()}, sector-share jumps {rep.flag_sector_share_jump.sum()}")
    if DIR21.exists() and "--no-compare" not in sys.argv:
        compare_editions()
    lines = [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(ROOT).as_posix()}"
             for p in [SRC] + sorted(OUT.glob("*.csv"))]
    (OUT / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n")
    print(f"{len(report)} country-years, {len(mats)} matrix cells, {len(panel)} panel rows")


if __name__ == "__main__":
    main()
