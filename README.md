
# weighting-audit

**Version 0.1.2 | Evaluation-unit sensitivity auditing for battery capacity prediction**

[English](README.md) | [简体中文](README_中文.md)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24642344.svg)](https://doi.org/10.5281/zenodo.24642344)

## 1. Overview

`weighting-audit` is an open-source Python utility for evaluating how the choice of aggregation unit affects comparisons of battery capacity prediction models.

The toolkit accepts two sets of paired predictions for the same held-out records:

- **Baseline:** predictions without measured capacity history.
- **History:** predictions incorporating previously measured capacity history.

It calculates record-weighted and cell-equally weighted mean absolute errors (MAEs), reports paired changes in prediction error, and detects sign reversals between evaluation units.

The software is model-agnostic. It evaluates supplied predictions and does not train or optimize prediction models.

## 2. Repository, version, and citation

| Item | Information |
|---|---|
| Software | weighting-audit |
| Current release | v0.1.2 |
| GitHub repository | [weighting-audit](https://github.com/suxvuw-regzu2-sivfIm/weighting-audit) |
| GitHub Release | [v0.1.2](https://github.com/suxvuw-regzu2-sivfIm/weighting-audit/releases/tag/v0.1.2) |
| Zenodo version DOI | [10.5281/zenodo.24642344](https://doi.org/10.5281/zenodo.24642344) |
| Python requirement | 3.10 or newer |
| Software license | MIT |
| Automated testing | GitHub Actions: Python 3.10, 3.11, and 3.12 |

The version-specific DOI identifies the archived v0.1.2 software release.

The previous release, v0.1.1, remains available at [GitHub](https://github.com/suxvuw-regzu2-sivfIm/weighting-audit/releases/tag/v0.1.1) and [Zenodo](https://doi.org/10.5281/zenodo.24641678).

Version 0.1.2 addresses public test-fixture and documentation issues and adds continuous integration checks.

## 3. Research motivation

Battery aging datasets contain repeated measurements from physical cells. Different cells can contribute different numbers of evaluation records because of experimental schedules, observation duration, and data availability.

Consequently, two valid MAE aggregation strategies can answer different scientific questions.

**Record-weighted evaluation** assigns equal weight to each record. Cells with more records have a larger contribution to the final error.

**Cell-equally weighted evaluation** first calculates MAE within each physical cell, then assigns equal weight to each cell.

If the effect of adding capacity history differs across cells, the two evaluation units can yield opposite conclusions regarding its apparent predictive value.

The toolkit makes this sensitivity explicit. Neither weighting scheme is assumed to be universally correct.

## 4. Main features

The software provides:

- Record-weighted MAE for both prediction branches.
- Cell-equally weighted MAE for both prediction branches.
- Paired error increments after adding capacity history.
- Evaluation-unit sign-reversal detection.
- Per-cell errors and observation-count summaries.
- An exact arithmetic identity for the difference between weighting strategies.
- Capacity-unit conversion between Ah, mAh, and uAh.
- Required-column and duplicate-record validation.
- Configurable handling of missing observations.
- JSON and CSV reports.
- Automated tests and KIT-derived demonstration datasets.

The toolkit does not perform model training, temporal validation, statistical confidence-interval estimation, or causal inference.

## 5. Installation

### Requirements

Python 3.10 or newer.

Core dependencies are NumPy and pandas. Optional dependencies support plotting, testing, and statistical analysis.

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

### Install the software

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

Expected version output for v0.1.2:

```text
weighting-audit 0.1.2
```

## 6. Reproduce the example evaluations

The repository includes paired predictions derived from the public KIT battery aging dataset.

The primary examples contain 3,744 evaluation records representing 228 physical battery cells.

### Random forest

```bash
weighting-audit examples/kit_rf_primary_3744.csv --out audit_results/rf
```

Expected MAEs, rounded to two decimals:

| Metric | Without history | With history |
|---|---:|---:|
| Record-weighted MAE (mAh) | 59.97 | 45.34 |
| Cell-equally weighted MAE (mAh) | 58.75 | 87.29 |

Capacity history reduces record-weighted error but increases cell-equally weighted error.

Expected diagnostic message:

```text
SIGN REVERSAL
```

### Ridge regression

```bash
weighting-audit examples/kit_ridge_primary_3744.csv --out audit_results/ridge
```

Expected MAEs, rounded to two decimals:

| Metric | Without history | With history |
|---|---:|---:|
| Record-weighted MAE (mAh) | 130.64 | 53.46 |
| Cell-equally weighted MAE (mAh) | 132.65 | 93.74 |

Capacity history improves both evaluation metrics for these Ridge predictions.

Expected diagnostic message:

```text
No sign reversal
```

These examples describe the supplied predictions. They do not demonstrate that all random forests produce reversals or that Ridge regression is inherently immune to them.

## 7. Input format and command-line options

Each input CSV row represents one paired evaluation record.

Default columns:

| Column | Description |
|---|---|
| `record_key` | Unique record identifier |
| `cell` | Physical battery-cell identifier |
| `q_Ah` | Measured capacity |
| `baseline_Ah` | Prediction without history |
| `history_Ah` | Prediction with history |

The two prediction branches must correspond to exactly the same records and prediction targets.

### Custom column names

```bash
weighting-audit predictions.csv \
  --cell battery_id \
  --truth measured_capacity \
  --baseline prediction_without_history \
  --history prediction_with_history \
  --record sample_id \
  --out audit_results/custom
```

### Capacity units

Supported input units are `Ah`, `mAh`, and `uAh`. Output errors are expressed in mAh.

For capacity and prediction columns measured in mAh:

```bash
weighting-audit predictions.csv \
  --truth-unit mAh \
  --baseline-unit mAh \
  --history-unit mAh \
  --out audit_results/mah
```

The program performs unit conversion according to the declared units. It cannot determine whether the original unit labels are scientifically correct.

### Missing observations

The default policy is to raise an error if required data are missing or nonfinite.

To exclude incomplete paired records:

```bash
weighting-audit predictions.csv \
  --missing drop \
  --out audit_results/complete_pairs
```

Rows are excluded from both prediction branches together. The number of excluded records is reported.

Such exclusions alter the evaluated population and should be disclosed.

### Record identifiers

Duplicate record identifiers are rejected when identifier checking is enabled.

If no reliable record identifier exists:

```bash
weighting-audit predictions.csv \
  --record none \
  --out audit_results/no_record_id
```

Disabling record-identifier checking reduces protection against accidental duplication.

## 8. Mathematical definitions

Let $N$ denote the number of represented physical cells.

For cell $i$, let $n_i$ be the number of evaluation records, $y_{ij}$ the observed capacity for record $j$, and $\hat{y}_{ij}^{(m)}$ the prediction from model branch $m$.

### 8.1 Within-cell mean absolute error

$$
E_i^{(m)} =
\frac{1}{n_i}
\sum_{j=1}^{n_i}
\left|y_{ij}-\hat{y}_{ij}^{(m)}\right|
$$

### 8.2 Record-weighted MAE

$$
L_{\mathrm{record}}^{(m)} =
\frac{\sum_{i=1}^{N}n_i E_i^{(m)}}
{\sum_{i=1}^{N}n_i}
$$

### 8.3 Cell-equally weighted MAE

$$
L_{\mathrm{cell}}^{(m)} =
\frac{1}{N}
\sum_{i=1}^{N}E_i^{(m)}
$$

### 8.4 Paired error increments

Define the within-cell error increment:

$$
d_i =
E_i^{(\mathrm{history})}
-
E_i^{(\mathrm{baseline})}
$$

The record-weighted increment is:

$$
\Delta_{\mathrm{record}} =
\frac{\sum_{i=1}^{N}n_i d_i}
{\sum_{i=1}^{N}n_i}
$$

The cell-equally weighted increment is:

$$
\Delta_{\mathrm{cell}} =
\frac{1}{N}\sum_{i=1}^{N}d_i
$$

Interpretation:

- Negative increment: lower MAE with history.
- Positive increment: higher MAE with history.
- Zero increment: no aggregate MAE change under that evaluation unit.

### 8.5 Sign reversal

A sign reversal occurs when the increments have opposite nonzero signs:

$$
\Delta_{\mathrm{record}}
\cdot
\Delta_{\mathrm{cell}} < 0
$$

The software applies a small numerical tolerance to avoid identifying floating-point rounding effects as sign reversals.

A sign reversal is a descriptive result, not a statistical significance test.

### 8.6 Exact weighting identity

Define the mean number of records per cell:

$$
\bar{n} =
\frac{1}{N}\sum_{i=1}^{N}n_i
$$

Define the mean within-cell error increment:

$$
\bar{d} =
\frac{1}{N}\sum_{i=1}^{N}d_i
$$

Define the population covariance term across cells:

$$
C_{nd} =
\frac{1}{N}
\sum_{i=1}^{N}
(n_i-\bar{n})(d_i-\bar{d})
$$

The two aggregate increments satisfy the exact identity:

$$
\Delta_{\mathrm{record}}
-
\Delta_{\mathrm{cell}}
=
\frac{C_{nd}}{\bar{n}}
$$

Here, $C_{nd}$ is calculated using divisor $N$, not $N-1$.

This equality is an arithmetic identity for the evaluated records. It does not establish that observation frequency causally determines prediction error.

Both evaluation units are legitimate for appropriately defined evaluation objectives.

## 9. Output files

Each successful execution generates:

| File | Content |
|---|---|
| `summary.json` | Aggregate MAEs, paired increments, counts, reversal status, and weighting statistics |
| `per_cell.csv` | Per-cell record counts and paired model errors |
| `record_counts.csv` | Frequency distribution of record counts across cells |

Example output layout:

```text
audit_results/
├── rf/
│   ├── summary.json
│   ├── per_cell.csv
│   └── record_counts.csv
└── ridge/
    ├── summary.json
    ├── per_cell.csv
    └── record_counts.csv
```

## 10. Automated testing

Run:

```bash
python -m unittest discover -s tests -v
```

The test suite addresses error aggregation, sign reversals, numerical identities, unit conversion, missing observations, record identifiers, and reference examples.

GitHub Actions successfully completed the configured test jobs on Python 3.10, 3.11, and 3.12 for the v0.1.2 release.

Passing software tests does not independently validate the original model training or prove transferability to other battery datasets.

## 11. Data provenance

### KIT source dataset

The demonstration predictions are derived from the KIT Luh–Blank battery aging dataset.

Original data DOI:

https://doi.org/10.35097/1969

The bundled CSV examples are derived held-out prediction records, not newly collected laboratory measurements.

### Stanford source dataset

The associated research also uses a separately collected Stanford battery aging dataset:

https://doi.org/10.17605/OSF.IO/J2SN4

The current public toolkit does not bundle the Stanford raw measurements or complete external-validation scripts.

Stanford future-capacity analysis and KIT retrospective weighting sensitivity are distinct evaluation tasks.

For source attribution, licensing conditions, and processing provenance, see [DATA_PROVENANCE.md](DATA_PROVENANCE.md).

## 12. Reproducibility scope

This public repository supports:

1. Installation and execution of the toolkit.
2. Automated software testing.
3. Reproduction of selected KIT paired MAE comparisons from bundled prediction files.
4. Inspection of per-cell errors and record-count distributions.
5. Verification of the exact weighting identity.

The public repository does not currently include complete workflows for:

- Raw KIT data reconstruction.
- Original model training and hyperparameter selection.
- Full hierarchical resampling and model refitting.
- Stanford raw-data processing and external prediction.
- Generation of every manuscript figure and supplementary result.

Therefore, this toolkit is not an end-to-end reproducibility archive of the entire associated manuscript.

## 13. Limitations

- The outputs depend on the supplied prediction records.
- A sign reversal does not itself establish statistical significance.
- The toolkit does not independently detect model-training leakage.
- Observation-count associations are not causal evidence.
- It does not establish universal conclusions across battery chemistries or laboratories.
- It does not make operational battery-safety decisions.

Scientific inference should account for repeated observations within physical cells and possible dependencies among cells sharing experimental conditions.

## 14. Repository structure

```text
weighting-audit/
├── .github/
│   └── workflows/
├── weighting_audit/
│   ├── __init__.py
│   ├── core.py
│   └── cli.py
├── tests/
├── examples/
├── DATA_PROVENANCE.md
├── CITATION.cff
├── README.md
├── README_中文.md
├── pyproject.toml
├── LICENSE
└── .gitignore
```

## 15. License and authors

The authors' original software code is released under the MIT License; see [LICENSE](LICENSE).

Third-party measurement datasets remain subject to their original licensing and attribution requirements.

**Authors:** Jialong Zhou and Long Lin

## 16. Software citation

For work using this software release, cite:

Zhou, J., and Lin, L. (2026). *weighting-audit: Evaluation-unit sensitivity auditing for battery capacity prediction* (Version 0.1.2) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.24642344

Version-specific source code:

https://github.com/suxvuw-regzu2-sivfIm/weighting-audit/releases/tag/v0.1.2

The version-specific DOI should be preferred when reproducing the evaluation results associated with this release.
