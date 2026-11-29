# weighting-audit

**Version 0.1.2 (release preparation) — Evaluation-unit sensitivity in battery capacity prediction**

[English](README.md) | [简体中文](README_中文.md)

`weighting-audit` is an open-source, model-agnostic Python utility for auditing two sets of paired **held-out** capacity predictions: one without previously measured capacity history and one with capacity history. It computes mean absolute error (MAE) by record and by physical cell and flags opposite signs in the associated paired error increments.

**Scope:** The public repository distributes the evaluation utility, automated tests, and selected KIT-derived prediction examples. It does **not** contain the complete raw KIT reconstruction, training/refitting/bootstrap pipeline, Stanford external analysis, or manuscript figure-generation scripts.

## Software, version and citation

- Source: https://github.com/suxvuw-regzu2-sivfIm/weighting-audit
- Source license: [MIT](LICENSE) for original software code; see [data provenance](DATA_PROVENANCE.md) for the separate upstream data terms.
- Current patch under preparation: `v0.1.2` (corrects a test fixture path and documentation; **not yet archived**).
- Previous GitHub release: [v0.1.1](https://github.com/suxvuw-regzu2-sivfIm/weighting-audit/releases/tag/v0.1.1).
- Previous v0.1.1 Zenodo version DOI: [10.5281/zenodo.24641678](https://doi.org/10.5281/zenodo.24641678).
- **v0.1.2 DOI:** pending its own GitHub Release and Zenodo archiving. **Do not cite the v0.1.1 DOI as the v0.1.2 archive.**

Authors: **Jialong Zhou and Long Lin**. Corresponding author: **Long Lin**, `linlongprofessor@outlook.com`.

## Why compare evaluation units?

For longitudinal datasets, cells contribute unequal numbers of measurements. Equal weight per **record** gives more influence to heavily observed cells; equal weight per **cell** first averages within each cell. Both are defensible for different target populations. They can disagree about whether a particular input feature improves an already fitted prediction model.

The utility reports both. A sign reversal is a **descriptive** observation, not evidence of statistical significance, leakage, or causality.

## Installation

Requires **Python >= 3.10**.

```bash
git clone https://github.com/suxvuw-regzu2-sivfIm/weighting-audit.git
cd weighting-audit
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[test]"
weighting-audit --version
```

After the patch is applied, the expected version is `weighting-audit 0.1.2`.

## Reproduce the bundled evaluations

From the repository root:

```bash
weighting-audit examples/kit_rf_primary_3744.csv --out audit_results/rf
weighting-audit examples/kit_ridge_primary_3744.csv --out audit_results/ridge
```

Both CSV files contain **3,744 matched evaluation records from 228 physical cells**. Expected MAEs (mAh, rounded to two decimals):

| Model | Evaluation unit | Without history | With history |
|---|---|---:|---:|
| Random forest | Record weighted | 59.97 | 45.34 |
| Random forest | Cell equally weighted | 58.75 | 87.29 |
| Ridge | Record weighted | 130.64 | 53.46 |
| Ridge | Cell equally weighted | 132.65 | 93.74 |

The random-forest example gives `SIGN REVERSAL`. The Ridge example gives `No sign reversal`. The examples demonstrate a **model- and evaluation-unit-dependent** contrast; they do not establish a universal rule about either estimator.

### CSV schema

Default required columns:

| Column | Meaning |
|---|---|
| `record_key` | Unique evaluation-record identifier |
| `cell` | Physical cell identifier |
| `q_Ah` | Measured capacity |
| `baseline_Ah` | Prediction without prior capacity history |
| `history_Ah` | Prediction with prior capacity history |

All default capacities are in **Ah**; outputs are in **mAh**. Input units can be declared separately using `--truth-unit`, `--baseline-unit`, `--history-unit` (choices: `Ah`, `mAh`, `uAh`). For custom column names, see `weighting-audit --help` and the `--cell`, `--truth`, `--baseline`, `--history`, and `--record` options. Use `--record none` only if stable record IDs are unavailable.

By default missing or nonfinite values raise an error. `--missing drop` removes incomplete paired rows from both comparisons and reports how many were excluded. Record identifiers must otherwise be unique.

## Mathematical definition

Let $N$ be the number of physical cells; cell $i$ has $n_i$ evaluation records. For model branch $m$, the cell-level MAE is

$$
E_i^{(m)} = \frac{1}{n_i} \sum_{j=1}^{n_i} \left|y_{ij}-\hat{y}_{ij}^{(m)}\right|.
$$

Record-weighted and cell-equally weighted MAEs are

$$
L_{\mathrm{record}}^{(m)} = \frac{\sum_{i=1}^{N} n_i E_i^{(m)}}{\sum_{i=1}^{N} n_i},
$$

$$
L_{\mathrm{cell}}^{(m)} = \frac{1}{N}\sum_{i=1}^{N}E_i^{(m)}.
$$

Define the cell-level error increment as $d_i=E_i^{(\mathrm{history})}-E_i^{(\mathrm{baseline})}$. Negative means lower error with history. Then

$$
\Delta_{\mathrm{record}}=\frac{\sum_i n_i d_i}{\sum_i n_i}, \qquad
\Delta_{\mathrm{cell}}=\frac{1}{N}\sum_i d_i.
$$

The program flags a sign reversal only for increments of opposite nonzero sign, allowing a small numerical tolerance. With population covariance calculated equally across cells,

$$
\Delta_{\mathrm{record}}-\Delta_{\mathrm{cell}}
=\frac{\operatorname{Cov}_{\mathrm{cells}}(n_i,d_i)}{\operatorname{Mean}_{\mathrm{cells}}(n_i)}.
$$

This is an exact arithmetic identity for the evaluated sample. It does **not** imply that observation frequency causes the error differences.

## Outputs

Each command writes three files under the directory named by `--out`:

- `summary.json`: sample counts, four MAEs, two increments, reversal flag, weighting identity.
- `per_cell.csv`: cell-level record counts and model errors.
- `record_counts.csv`: distribution of observation counts across cells.

## Automated tests and CI

```bash
python -m unittest discover -s tests -v
```

The tests include synthetic sign reversals, units, input errors, duplicate IDs, missing rows, and KIT examples. Version `0.1.2` also fixes a regression test that had referred to unpublished files under `output/`; it now uses the public `examples/kit_*_primary_3744.csv` files. The included GitHub Actions workflow runs the tests on Python 3.10, 3.11, and 3.12 after each push or pull request. Check the **Actions** tab for actual run results; a configured workflow is not itself proof of a passed run.

## Data provenance and reproducibility limits

The KIT-derived evaluation predictions originate from **Luh and Blank**, *Comprehensive battery aging dataset*, KIT result-data version 2, DOI [10.35097/1969](https://doi.org/10.35097/1969), licensed upstream under **CC BY 4.0**. The included examples are derived **prediction records**, not new measurements. Source attribution and changes are described in [DATA_PROVENANCE.md](DATA_PROVENANCE.md).

The associated study also analyzes an independent Stanford dataset, DOI [10.17605/OSF.IO/J2SN4](https://doi.org/10.17605/OSF.IO/J2SN4), but **the Stanford input data and external-validation code are not included in this public repository**. This external future-capacity task does not independently replicate the KIT retrospective evaluation-unit reversal.

The utility cannot verify the upstream cross-validation splits, refit models, calculate the paper's hierarchical confidence intervals, or diagnose causal mechanisms. The archived v0.1.1 release is a fixed historical snapshot; updates to `main` do not change the bytes of that Zenodo deposit.

## License

The original software implementation is licensed under [MIT](LICENSE). The KIT-derived example data retain separate upstream dataset attribution and applicable CC BY 4.0 requirements. See [DATA_PROVENANCE.md](DATA_PROVENANCE.md).

## Citation

See [CITATION.cff](CITATION.cff) for the citation metadata of the current source. The **v0.1.2 version-specific DOI** will be added after the new version has actually been archived. For work using v0.1.1, cite the [archived v0.1.1 record](https://doi.org/10.5281/zenodo.24641678).
