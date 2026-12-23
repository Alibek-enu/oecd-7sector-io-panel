# A Harmonised Seven-Sector Input–Output Panel for 80 Economies, 1995–2022

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24622755.svg)](https://doi.org/10.5281/zenodo.24622755)

Aggregated matrices, validation checks and edition comparison derived from the OECD Input–Output Tables.

**Authors:** Seyit Kerimkhulle ([ORCID 0000-0002-5886-6064](https://orcid.org/0000-0002-5886-6064)), L.N. Gumilyov Eurasian National University, Astana, Kazakhstan; Alibek Adalbek ([ORCID 0000-0001-8543-2192](https://orcid.org/0000-0001-8543-2192)), L.N. Gumilyov Eurasian National University and S. Seifullin Kazakh Agro Technical Research University, Astana, Kazakhstan (corresponding author: alibek.adalbek@gmail.com)

**Dataset DOI (all versions):** [10.5281/zenodo.24622755](https://doi.org/10.5281/zenodo.24622755) · **Version:** 2.0.1 · **Code:** https://github.com/Alibek-enu/oecd-7sector-io-panel

**Funding:** Committee of Science of the Ministry of Science and Higher Education of the Republic of Kazakhstan (Grant No. AP26196337).

## Overview

The dataset aggregates the 50 × 50 intermediate-flow matrices of the 2025 edition of the OECD national Input–Output Tables (TTL: domestic output plus imports, current prices, USD million) for 80 economies and 1995–2022 into seven sectors, using one aggregation matrix that is identical for all economies and years. For 2240 country-years it provides 7 × 7 intermediate-flow matrices, technical coefficients, row and column totals, within-sector flows, gross output and value added, together with a validation report for every country-year, the aggregation bias of output multipliers and a seven-sector comparison of the 2021 and 2025 OECD editions for 66 economies (1995–2018).

## Sectors

| Code | Sector | OECD industries (ISIC Rev.4, 2025 edition) |
|---|---|---|
| AGR | Agriculture | A01, A02, A03 |
| MNG | Mining | B05, B06, B07, B08, B09 |
| MNF | Manufacturing | C10T12 … C31T33 (19 industries) |
| SRV | Services | D, E, I, J58T60, J61, J62_63, K, L, M, N, O, P, Q, R, S, T |
| CST | Construction | F |
| TRD | Trade | G |
| TRN | Transportation | H49, H50, H51, H52, H53 |

The full mapping is in `outputs/sector_mapping_50to7.csv`. Each sector is a union of complete ISIC Rev. 4 sections (AGR = A, MNG = B, MNF = C, CST = F, TRD = G, TRN = H, SRV = D, E and I–T); no section is split between sectors. The grouping of sections into sectors is the authors' choice, not a standard ISIC aggregation.

## Files

In the Zenodo record, the folders `outputs/` and `figures/` are provided as `outputs.zip` and `figures.zip` (Zenodo does not store folders); the GitHub repository contains them unpacked.

| File | Content |
|---|---|
| `IOTs_TTL.zip` | Original OECD 2025 edition TTL tables, 80 economies × 28 years (2240 files `<ISO3><YEAR>ttl.csv`) — Zenodo record only |
| `OECD_IOTs_2021_TTL_66.zip` | Copies of the OECD 2021 edition TTL workbooks (66 economies, 1995–2018) used for the edition comparison — Zenodo record only |
| `outputs/matrices_7x7_long.csv` | Aggregated 7 × 7 flows (`Flow_USD_bn`) and technical coefficients (`Tech_Coef`); 109,760 rows |
| `outputs/sector_panel.csv` | Sector-level panel: row and column totals, within-sector flow, output, value added, taxes on intermediates, other imports; 15,680 rows |
| `outputs/sector_mapping_50to7.csv` | 50-industry to 7-sector mapping |
| `outputs/validation_report.csv` | Quality checks and year-on-year flags for each country-year (2240 rows) |
| `outputs/aggregation_bias.csv` | Output multipliers from the 7 × 7 and 50 × 50 coefficients and the aggregation bias, by country, year and sector; 15,680 rows |
| `outputs/edition_comparison_2021_2025.csv` | Seven-sector totals from the 2021 and 2025 editions, 66 economies, 1995–2018; 11,088 rows |
| `outputs/SHA256SUMS.txt` | SHA-256 checksums of the source archive and all output files |
| `build_oecd_7sector.py` | Aggregation, validation, aggregation-bias and edition-comparison script |
| `figures/make_figures.py`, `figures/*.png`, `figures/*.pdf` | Figures 1–5 of the data descriptor and the script that draws them |

## Variables of `sector_panel.csv`

| Variable | Description | Unit |
|---|---|---|
| `Country` | ISO 3166-1 alpha-3 code | — |
| `Year` | 1995–2022 | — |
| `Sector_Code` | AGR, MNG, MNF, SRV, CST, TRD, TRN | — |
| `Row_total_USD_bn` | Row sum of the aggregated matrix: intermediate sales of the sector to all sectors | USD billion, current prices |
| `Column_total_USD_bn` | Column sum of the aggregated matrix: intermediate purchases of the sector from all sectors | USD billion, current prices |
| `Within_sector_USD_bn` | Diagonal element of the aggregated matrix | USD billion, current prices |
| `Output_USD_bn` | Gross output (OECD row `OUTPUT`) | USD billion, current prices |
| `Value_added_USD_bn` | Value added (OECD row `VALU`) | USD billion, current prices |
| `Taxes_on_intermediates_USD_bn` | Taxes less subsidies on intermediate products (OECD row `TXS_INT_FNL`) | USD billion, current prices |
| `Other_imports_USD_bn` | Other intermediate imports (OECD row `IMP_OTHER`) | USD billion, current prices |

`Tech_Coef` in `matrices_7x7_long.csv` is the intermediate input from the supplying sector per US dollar of output of the using sector; it is empty when the output of the using sector is zero (mining in Singapore).

## Method

With **Z** the 50 × 50 intermediate block, **x** industry output and **S** the 7 × 50 aggregation matrix (one unit per column):

```
Z~ = 1e-3 · S Z Sᵀ      x~ = 1e-3 · S x          (USD million → USD billion)
row totals    r = Z~ 1      column totals    q = (1ᵀ Z~)ᵀ
technical coefficients   a~_kl = z~_kl / x~_l
```

Within-sector flows (the diagonal) are included in the row and column totals.

## Validation

Construction checks (hold by design): every industry is mapped to exactly one sector; the sums of row and column totals are equal (max. difference 5.5 × 10⁻¹² USD bn).

Error-detection checks, for each of the 2240 country-years: no missing values in the source tables and no negative intermediate flows; column balance `Σ_i z_ij + IMP_OTHER_j + TXS_INT_FNL_j + VALU_j = OUTPUT_j` within 0.06% of total output and, at the sector level, relative to the output of each sector (median 2.5 × 10⁻⁶; above 0.1% only in São Tomé and Príncipe, max. 3.9%, because of rounding in very small sectors); the row `TOTAL` matches `OUTPUT` within 0.007%; and year-on-year flags for changes of more than 10 percentage points in the within-sector share or in a sector's share of intermediate sales (32 flagged country-years in 12 economies). Results are in `outputs/validation_report.csv`.

## Aggregation bias

`outputs/aggregation_bias.csv` compares, for each country-year and sector, the output multiplier from the 7 × 7 Leontief inverse with the output-weighted mean of the 50-industry multipliers. The median absolute bias is 1.5% (90th percentile 4.7%); for the services sector it is 1.7%.

## Source data and editions

* **2025 edition** (main dataset): OECD Input-Output Tables (IOTs), 2025 ed., https://www.oecd.org/en/data/datasets/input-output-tables.html, downloaded on 23 October 2026. SHA-256 of `IOTs_TTL.zip`: `2ab6a8db08f7e532e8468fed44cf8b9c7a73894ed75e10dad36ed1e1fa0096c4`.
* **2021 edition** (edition comparison only): OECD Input-Output Tables (IOTs), 2021 ed., downloaded in November 2022 from https://www.oecd.org/sti/ind/input-outputtables.htm. This edition is no longer available at that address; a copy is preserved at https://db.nomics.world/OECD/IOTS_2021. The copies included here are corrected versions. Two corrections were made: (i) the damaged header of column D49 was restored in the 1995–1997 sheets of Argentina (values unchanged); (ii) the 2008 sheet of Thailand, which in the downloaded copy had been filled by interpolation of the 2007 and 2009 values, was replaced in version 2.0.0 with the official 2021-edition values from the DBnomics mirror. In the 1995 table of Brunei Darussalam, 3 blank cells are treated as zeros.

Do not combine series from the two editions for the same economy: in the median economy total intermediate flows differ by about 2% and sector shares by 1.3 percentage points, but in 16 economies sector shares differ by more than 2 percentage points.

## Reproduction

```bash
pip install -r requirements.txt
# place IOTs_TTL.zip next to the script; to rebuild the edition comparison,
# unzip OECD_IOTs_2021_TTL_66.zip into a folder named "Data Base OECD 45"
python build_oecd_7sector.py            # writes outputs/ (about 2 minutes with the comparison)
python figures/make_figures.py          # redraws Figures 1–5
sha256sum -c outputs/SHA256SUMS.txt     # verify file integrity
```

Tested with Python 3.10, NumPy 2.2.6, pandas 2.3.3, openpyxl 3.1.5 and Matplotlib 3.10.9.

## Usage notes

* Values are in current prices and US dollars; year-to-year changes include price and exchange-rate effects. Technical coefficients do not depend on the currency but reflect relative prices. For volumes, deflate with sectoral gross output price indices, preferably at the 50-industry level before aggregation (see the data descriptor, Section 4).
* TTL tables include domestic output and imports together; multipliers based on TTL coefficients overstate domestic effects. For import dependence or supply-chain analysis, use the OECD domestic and import tables.
* Check the year-on-year flags in `validation_report.csv` before interpreting year-to-year changes.
* Aggregation into seven sectors loses detail and may affect indicators such as multipliers (median bias 1.5%, see `aggregation_bias.csv`); use the original 50-industry tables for detailed analysis.
* Any other aggregation can be produced by editing the `MAPPING` dictionary in `build_oecd_7sector.py`.

## Licence and attribution

* Data (derived files in `outputs/` and `figures/`): Creative Commons Attribution 4.0 International (CC BY 4.0). See `LICENSE-DATA.md`.
* Code (`*.py`): MIT licence. See `LICENSE`.
* Original OECD values remain subject to the OECD terms and conditions. When using the data, cite the OECD as the original source. *This is an adaptation of an original work by the OECD. The opinions expressed and arguments employed in this adaptation should not be reported as representing the official views of the OECD or of its Member countries.*

## How to cite

Please cite the data descriptor and the dataset:

Kerimkhulle, S.; Adalbek, A. A Harmonised Seven-Sector Input–Output Panel for 80 Economies, 1995–2022: Aggregated Matrices, Validation Checks and Edition Comparison Derived from the OECD Input–Output Tables. *Data* **2026**, *11*, 349. https://doi.org/10.3390/data11120349

Kerimkhulle, S.; Adalbek, A. A Harmonised Seven-Sector Input–Output Panel for 80 Economies, 1995–2022 (Version 2.0.1) [Data set]. Zenodo, 2026. https://doi.org/10.5281/zenodo.24622755

## Version history

* **2.0.1** (14 December 2026; https://doi.org/10.5281/zenodo.25194322): figures redrawn at the final print width (smallest text 8 pt, Palatino-compatible typeface, 600 dpi PNG); new technical-coefficient heatmap (Figure 4); flag counts added to Figure 3; edition-revision chart split (Figure 5); Figure 1 kept inside the canvas. Data files are unchanged.
* **2.0.0** (11 December 2026, revision of the data descriptor; https://doi.org/10.5281/zenodo.25094107): corrected 2008 sheet of Thailand in `OECD_IOTs_2021_TTL_66.zip` (only `edition_comparison_2021_2025.csv` changes, for THA 2008); new sector-level identity checks and year-on-year flags in `validation_report.csv`; new file `aggregation_bias.csv`; revised figures. `matrices_7x7_long.csv`, `sector_panel.csv` and `sector_mapping_50to7.csv` are unchanged.
* **1.0.0** (November 2026): first release, https://doi.org/10.5281/zenodo.24622756.
