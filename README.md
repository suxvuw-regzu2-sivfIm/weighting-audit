
# weighting-audit

**Version 0.1.2 | Evaluation-unit sensitivity auditing for battery capacity prediction**

[English](README.md) | [简体中文](README_中文.md)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24642344.svg)](https://doi.org/10.5281/zenodo.24642344)

## 1. Overview

`weighting-audit` is an open-source Python toolkit for examining how the choice of evaluation unit affects comparisons of battery capacity prediction models.

The toolkit accepts paired predictions for the same held-out observations:

- **Baseline:** predictions without measured capacity history.
- **History:** predictions incorporating previously measured capacity history.

It calculates record-weighted and cell-equally weighted mean absolute errors (MAEs), reports the change in error after incorporating capacity history, and identifies sign reversals between the two evaluation units.

The toolkit is model-agnostic. It evaluates supplied predictions and does not train or optimize prediction models.

## 2. Repository and software release

| Item | Information |
|---|---|
| Software | weighting-audit |
| Current version | v0.1.2 |
| GitHub | [Source repository](https://github.com/suxvuw-regzu2-sivfIm/weighting-audit) |
| Release | [GitHub v0.1.2](https://github.com/suxvuw-regzu2-sivfIm/weighting-audit/releases/tag/v0.1.2) |
| Zenodo DOI | [10.5281/zenodo.24642344](https://doi.org/10.5281/zenodo.24642344) |
| Language | Python |
| Python requirement | 3.10 or newer |
| Software license | MIT |
| Continuous integration | Python 3.10, 3.11, and 3.12 |

Version 0.1.2 provides fixes to publicly distributed tests, restores the required evaluation module, and includes automated testing across supported Python environments.

The previous version remains available through [GitHub v0.1.1](https://github.com/suxvuw-regzu2-sivfIm/weighting-audit/releases/tag/v0.1.1) and its [Zenodo record](https://doi.org/10.5281/zenodo.24641678).

The version-specific DOI for the current release is 10.5281/zenodo.24642344.

## 3. Research motivation

Longitudinal battery aging datasets contain repeated measurements from multiple physical cells. Different cells may contribute unequal numbers of observations because of experimental schedules, aging duration, and data availability.

Two common evaluation approaches therefore summarize prediction performance differently.

**Record-weighted evaluation** assigns equal weight to each evaluation record. Cells with more records have greater influence on the aggregate error.

**Cell-equally weighted evaluation** first averages prediction error within each physical cell and then assigns equal weight to every represented cell.

When the effect of incorporating capacity history differs among cells, these evaluation approaches can give different conclusions about the apparent benefit of that input.

The toolkit reports both evaluation units and identifies situations in which their conclusions have opposite signs.

Neither weighting approach is universally preferable. The appropriate evaluation unit depends on the population and scientific question being considered.

## 4. Main functionality

The toolkit provides:

- Record-weighted MAE for both prediction branches.
- Cell-equally weighted MAE for both prediction branches.
- Paired changes in error after including capacity history.
- Detection of evaluation-unit sign reversals.
- Per-cell record counts and prediction errors.
- An exact arithmetic identity describing the weighting difference.
- Capacity-unit conversion between Ah, mAh, and uAh.
- Validation of required input columns.
- Duplicate-record checking.
- Configurable handling of missing observations.
- Machine-readable JSON and CSV outputs.
- Automated tests and KIT-derived prediction examples.

The toolkit performs post-hoc evaluation. It does not train prediction models, select hyperparameters, estimate statistical confidence intervals, or perform causal inference.

## 5. Installation

### Requirements

Python 3.10 or newer is required.

The core dependencies are NumPy and pandas. Optional dependencies are provided for plotting, statistical analysis, and testing.

### Clone the repository

```bash
git clone https://github.com/suxvuw-regzu2-sivfIm/weighting-audit.git
cd weighting-audit
```

### Create a virtual environment

On macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Install the toolkit

Core installation:

```bash
python -m pip install -e .
```

Installation with optional dependencies:

```bash
python -m pip install -e ".[test,plot,statistics]"
```

### Verify installation

```bash
weighting-audit --version
weighting-audit --help
```

Expected output:

```text
weighting-audit 0.1.2
```

## 6. Reproduce the example evaluations

The repository contains paired prediction examples derived from the public KIT battery aging dataset.

Each primary example contains 3,744 evaluation records from 228 physical battery cells.

### 6.1 Random forest

Run:

```bash
weighting-audit examples/kit_rf_primary_3744.csv --out audit_results/rf
```

Expected results, rounded to two decimal places:

| Metric | Without history | With history |
|---|---:|---:|
| Record-weighted MAE (mAh) | 59.97 | 45.34 |
| Cell-equally weighted MAE (mAh) | 58.75 | 87.29 |

In this example, adding capacity history decreases record-weighted MAE but increases cell-equally weighted MAE.

Expected diagnostic output:

```text
SIGN REVERSAL
```

### 6.2 Ridge regression

Run:

```bash
weighting-audit examples/kit_ridge_primary_3744.csv --out audit_results/ridge
```

Expected results, rounded to two decimal places:

| Metric | Without history | With history |
|---|---:|---:|
| Record-weighted MAE (mAh) | 130.64 | 53.46 |
| Cell-equally weighted MAE (mAh) | 132.65 | 93.74 |

In this example, adding capacity history reduces MAE under both evaluation units.

Expected diagnostic output:

```text
No sign reversal
```

These comparisons describe the supplied prediction records. They do not imply that all random-forest models produce reversals or that Ridge regression cannot produce them.

## 7. Input data and command-line options

Each input CSV row represents one paired evaluation record.

The default columns are:

| Column | Description |
|---|---|
| `record_key` | Unique evaluation-record identifier |
| `cell` | Physical battery-cell identifier |
| `q_Ah` | Observed capacity |
| `baseline_Ah` | Prediction without capacity history |
| `history_Ah` | Prediction with capacity history |

The prediction branches must refer to the same evaluation records and prediction target.

### 7.1 Custom column names

```bash
weighting-audit predictions.csv --cell battery_id --truth measured_capacity --baseline prediction_without_history --history prediction_with_history --record sample_id --out audit_results/custom
```

### 7.2 Capacity units

Supported input units are:

- `Ah`
- `mAh`
- `uAh`

The tool reports MAEs and error increments in mAh.

For data already measured in mAh:

```bash
weighting-audit predictions.csv --truth-unit mAh --baseline-unit mAh --history-unit mAh --out audit_results/mah
```

The program converts values according to the declared units. It cannot determine whether the original unit labels are scientifically correct.

### 7.3 Missing observations

By default, missing or nonfinite required values cause an error.

To remove incomplete paired records:

```bash
weighting-audit predictions.csv --missing drop --out audit_results/complete_pairs
```

Incomplete rows are excluded from both prediction branches together.

The number of excluded records is reported. Such exclusions change the evaluation population and should be disclosed.

### 7.4 Record identifiers

The software checks record identifiers for duplicates when this feature is enabled.

If no stable record identifier is available, the check can be disabled:

```bash
weighting-audit predictions.csv --record none --out audit_results/no_record_id
```

This option reduces protection against duplicate observations and should be used cautiously.

## 8. Mathematical definitions

This section uses plain-text mathematical notation to ensure compatibility with GitHub Markdown and other documentation viewers.

No LaTeX renderer is required.

### 8.1 Symbols

- `N`: number of represented physical battery cells.
- `i`: physical-cell index, from 1 to N.
- `n_i`: number of evaluated records belonging to cell i.
- `j`: record index within cell i.
- `y_ij`: observed capacity for record j of cell i.
- `pred_ij(m)`: predicted capacity from model branch m.
- `E_i(m)`: mean absolute error for cell i under model branch m.
- `SUM`: summation over the indicated index range.
- `ABS`: absolute value.

The model branch m is either `baseline` or `history`.

### 8.2 Within-cell mean absolute error

For each physical cell, calculate the average absolute prediction error:

`E_i(m) = SUM(j=1..n_i, ABS(y_ij - pred_ij(m))) / n_i`

This expression is equivalent to averaging the absolute residuals of all evaluated records belonging to the same cell.

### 8.3 Record-weighted MAE

Each evaluation record receives equal weight:

`L_record(m) = SUM(i=1..N, n_i * E_i(m)) / SUM(i=1..N, n_i)`

Cells with more evaluation records have greater influence on the aggregate result.

### 8.4 Cell-equally weighted MAE

Each represented physical cell receives equal weight:

`L_cell(m) = SUM(i=1..N, E_i(m)) / N`

This is the arithmetic mean of the within-cell MAEs.

### 8.5 Paired error increments

Define the error increment for each cell after including capacity history:

`d_i = E_i(history) - E_i(baseline)`

The record-weighted increment is:

`Delta_record = SUM(i=1..N, n_i * d_i) / SUM(i=1..N, n_i)`

The cell-equally weighted increment is:

`Delta_cell = SUM(i=1..N, d_i) / N`

Under this sign convention:

- Negative increment: lower MAE with history.
- Positive increment: higher MAE with history.
- Zero increment: no change in aggregate MAE.

### 8.6 Sign reversal

A sign reversal occurs when the two increments have opposite nonzero signs:

`Delta_record * Delta_cell < 0`

The implementation uses a small numerical tolerance when checking signs to avoid classifying floating-point rounding effects as meaningful reversals.

A sign reversal is a descriptive feature of the supplied predictions, not a statistical significance test.

### 8.7 Exact weighting identity

First define the mean number of evaluation records per cell:

`n_bar = SUM(i=1..N, n_i) / N`

Define the mean cell-level error increment:

`d_bar = SUM(i=1..N, d_i) / N`

Define the population covariance term across physical cells:

`C_nd = SUM(i=1..N, (n_i - n_bar) * (d_i - d_bar)) / N`

The difference between the two aggregate increments satisfies:

`Delta_record - Delta_cell = C_nd / n_bar`

The covariance term uses divisor N, rather than N-1.

This identity is exact for the evaluated records. It shows that the difference between aggregation strategies depends on the association between cell-level record counts and cell-level error increments.

It does not establish that observation frequency causally determines model errors.

### 8.8 Interpretation

The two evaluation units answer different questions.

Record-weighted evaluation describes average error across evaluated records. Cell-equally weighted evaluation describes average within-cell error across represented physical cells.

The toolkit reports both quantities without selecting a universally preferred model or aggregation strategy.

Formal statistical inference requires additional analysis appropriate to the dependence structure of the data.

## 9. Output files

Each successful command creates three files in the directory specified by `--out`.

| File | Content |
|---|---|
| `summary.json` | Aggregate MAEs, increments, counts, reversal status, and weighting statistics |
| `per_cell.csv` | Per-cell record counts and paired errors |
| `record_counts.csv` | Distribution of record counts across cells |

Example:

```text
audit_results/
  rf/
    summary.json
    per_cell.csv
    record_counts.csv
  ridge/
    summary.json
    per_cell.csv
    record_counts.csv
```

The output files support independent inspection of the paired evaluation results.

## 10. Automated testing

Run from the repository root:

```bash
python -m unittest discover -s tests -v
```

Tests cover error aggregation, sign reversals, numerical identities, capacity-unit conversion, missing observations, duplicate identifiers, input validation, and reference predictions.

GitHub Actions successfully completed the configured test jobs for Python 3.10, 3.11, and 3.12 for the v0.1.2 release.

Passing the software tests does not independently validate the original model-training pipeline or prove transferability to other battery datasets.

## 11. Data sources and provenance

### 11.1 KIT dataset

The example predictions were derived from the publicly available KIT Luh-Blank battery aging dataset.

Original source:

https://doi.org/10.35097/1969

The examples are derived held-out prediction records, not newly measured laboratory data.

The source dataset is subject to its original attribution and reuse terms.

### 11.2 Stanford dataset

The associated research also examines an independent Stanford battery aging dataset.

Original source:

https://doi.org/10.17605/OSF.IO/J2SN4

The public toolkit repository does not include the Stanford raw measurements or complete external-validation scripts.

The Stanford future-capacity analysis is a distinct task and does not independently replicate the retrospective KIT weighting reversal.

Further information is available in [DATA_PROVENANCE.md](DATA_PROVENANCE.md).

## 12. Reproducibility scope

The public repository supports:

1. Installing and running the evaluation toolkit.
2. Executing automated software tests.
3. Reproducing selected paired MAE comparisons from bundled KIT-derived predictions.
4. Examining per-cell error and record-count distributions.
5. Verifying the exact weighting identity.

The repository does not currently include complete workflows for:

- Raw KIT measurement reconstruction.
- Original model training and hyperparameter selection.
- Full hierarchical resampling and refitting.
- Stanford raw-data processing and external prediction.
- Recreating all manuscript figures and supplementary results.

This repository is therefore a reusable evaluation toolkit, not a full end-to-end reproduction archive for the associated research.

## 13. Limitations

The toolkit has the following limitations:

- Results depend on the supplied evaluation records.
- A sign reversal is not itself a statistical significance test.
- The toolkit does not verify that model training was leakage-free.
- Associations between observation counts and error changes are not causal evidence.
- Results are not automatically transferable to other battery chemistries or laboratories.
- The toolkit does not provide battery safety or operational decisions.

Scientific inference should account for repeated observations within cells and potential dependencies among cells sharing experimental conditions.

## 14. Repository structure

```text
weighting-audit/
  .github/
    workflows/
  weighting_audit/
    __init__.py
    core.py
    cli.py
  tests/
  examples/
  DATA_PROVENANCE.md
  CITATION.cff
  README.md
  README_中文.md
  pyproject.toml
  LICENSE
  .gitignore
```

## 15. License and authors

The original software implementation is distributed under the [MIT License](LICENSE).

Third-party datasets remain subject to their respective attribution, licensing, and redistribution terms.

**Authors:** Jialong Zhou and Long Lin

## 16. Software citation

For research using this archived software version, cite:

Zhou, J., and Lin, L. (2026). *weighting-audit: Evaluation-unit sensitivity auditing for battery capacity prediction* (Version 0.1.2) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.24642344

Fixed GitHub release:

https://github.com/suxvuw-regzu2-sivfIm/weighting-audit/releases/tag/v0.1.2

The version-specific DOI is preferred when reproducing analyses associated with this software release.
