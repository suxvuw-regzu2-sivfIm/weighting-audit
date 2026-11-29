
# weighting-audit

**Version 0.1.1 | Evaluation-unit sensitivity auditing for battery capacity prediction**

[English](README.md) | [简体中文](README_中文.md)

## 1. Overview

`weighting-audit` is an open-source Python toolkit for examining how the choice of evaluation unit affects comparisons between battery capacity prediction models.

The toolkit accepts paired predictions for the same held-out records: a baseline model without measured capacity history and a model incorporating capacity history. It calculates record-weighted and cell-equally weighted mean absolute errors (MAEs), evaluates the error increment associated with capacity history, and identifies cases in which the direction of the comparison reverses between evaluation units.

The software is model-agnostic. It evaluates supplied predictions and does not train prediction models.

**Repository:** https://github.com/suxvuw-regzu2-sivfIm/weighting-audit

| Item | Information |
|---|---|
| Software | weighting-audit |
| Version | 0.1.1 |
| Programming language | Python |
| Python requirement | 3.10 or newer |
| Source code | Public GitHub repository |
| Software license | MIT |
| GitHub Release | Pending |
| Zenodo DOI | Pending |

The GitHub source repository is already public. The versioned software archive and DOI will be added after the release process is completed.

## 2. Motivation

Battery aging datasets commonly contain repeated observations from multiple physical cells. Individual cells may contribute unequal numbers of evaluation records because of differences in experimental schedules, observation duration, and data availability.

This creates a distinction between two evaluation units.

- **Record-weighted evaluation:** every observation receives equal weight. Cells with more observations contribute more to the aggregate error.
- **Cell-equally weighted evaluation:** error is first averaged within each physical cell and then averaged across cells. Every represented cell contributes equally.

These approaches estimate different aggregate quantities. When the prediction-error change associated with capacity history varies across cells, the two approaches can produce different conclusions.

`weighting-audit` makes this sensitivity explicit and provides reproducible calculations for paired model comparisons.

Neither weighting strategy is universally preferable. Its interpretation depends on the intended evaluation population and scientific objective.

## 3. Main functions

The toolkit provides:

- Record-weighted MAE for both prediction branches.
- Cell-equally weighted MAE for both prediction branches.
- Paired error increments after adding capacity history.
- Detection of evaluation-unit sign reversals.
- Per-cell record counts and error summaries.
- An exact covariance-based weighting identity.
- Explicit capacity-unit conversion.
- Validation of required columns and record identifiers.
- Configurable handling of missing observations.
- JSON and CSV output files.
- Automated tests and KIT-derived example predictions.

The software performs post-hoc evaluation only. Model fitting, hyperparameter selection, temporal validation, uncertainty estimation, and causal inference are outside its core functionality.

## 4. Installation

### 4.1 Requirements

Python 3.10 or newer is required.

Core dependencies:

- NumPy
- pandas

Optional dependencies are available for testing, plotting, and statistical analysis.

### 4.2 Clone the repository

```bash
git clone https://github.com/suxvuw-regzu2-sivfIm/weighting-audit.git
cd weighting-audit
```

### 4.3 Create a virtual environment

On macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 4.4 Install

Install the core toolkit:

```bash
python -m pip install -e .
```

Or install the toolkit with optional dependencies:

```bash
python -m pip install -e ".[test,plot,statistics]"
```

### 4.5 Check installation

```bash
weighting-audit --version
weighting-audit --help
```

Expected version output:

```text
weighting-audit 0.1.1
```

## 5. Quick start

The repository includes paired prediction examples derived from the public KIT battery aging dataset.

### 5.1 Random forest

```bash
weighting-audit examples/kit_rf_primary_3744.csv --out audit_results/rf
```

Expected MAEs, rounded to two decimal places:

| Evaluation metric | Without history | With history |
|---|---:|---:|
| Record-weighted MAE (mAh) | 59.97 | 45.34 |
| Cell-equally weighted MAE (mAh) | 58.75 | 87.29 |

The record-weighted MAE decreases when capacity history is included, whereas the cell-equally weighted MAE increases.

The program reports:

```text
SIGN REVERSAL
```

### 5.2 Ridge regression

```bash
weighting-audit examples/kit_ridge_primary_3744.csv --out audit_results/ridge
```

Expected MAEs, rounded to two decimal places:

| Evaluation metric | Without history | With history |
|---|---:|---:|
| Record-weighted MAE (mAh) | 130.64 | 53.46 |
| Cell-equally weighted MAE (mAh) | 132.65 | 93.74 |

For Ridge regression, including capacity history decreases MAE under both evaluation units.

The program reports:

```text
No sign reversal
```

### 5.3 Example population

| Property | Value |
|---|---:|
| Paired evaluation records | 3,744 |
| Physical battery cells | 228 |
| Illustrated estimators | Random forest and Ridge |
| Evaluation units | Record and physical cell |
| Reported error unit | mAh |

These examples demonstrate that evaluation-unit sensitivity can depend on the supplied predictions and estimator. They do not imply that all random forests exhibit a reversal or that Ridge regression cannot exhibit one.

## 6. Input format

Each CSV row represents one paired evaluation record.

The default required columns are:

| Column | Description |
|---|---|
| `record_key` | Unique record identifier |
| `cell` | Physical battery-cell identifier |
| `q_Ah` | Measured capacity |
| `baseline_Ah` | Prediction without capacity history |
| `history_Ah` | Prediction with capacity history |

Additional columns may be present but are not required by the core calculation.

The two prediction branches must refer to the same observations and target definition. Predictions should be produced using an appropriate held-out evaluation procedure before being supplied to this tool.

### 6.1 Custom column names

```bash
weighting-audit predictions.csv \
  --cell battery_id \
  --truth measured_capacity \
  --baseline prediction_without_history \
  --history prediction_with_history \
  --record sample_id \
  --out audit_results/custom
```

### 6.2 Capacity units

Supported input units are `Ah`, `mAh`, and `uAh`.

Units can be specified separately for the measured capacity and both prediction columns.

For input values in mAh:

```bash
weighting-audit predictions.csv \
  --truth-unit mAh \
  --baseline-unit mAh \
  --history-unit mAh \
  --out audit_results/mah
```

All reported MAEs and error increments are expressed in mAh.

A incorrectly declared unit cannot be reliably identified from numerical values alone.

### 6.3 Missing observations

By default, missing or nonfinite required values produce an error.

To remove incomplete paired rows:

```bash
weighting-audit predictions.csv \
  --missing drop \
  --out audit_results/complete_pairs
```

Rows are excluded from both comparison branches together. The number of removed records is reported.

Exclusion of observations changes the evaluation population and should be disclosed in research applications.

### 6.4 Record identifiers

Record identifiers are checked for duplicates by default.

If stable record identifiers are unavailable, this check can be disabled:

```bash
weighting-audit predictions.csv \
  --record none \
  --out audit_results/no_record_id
```

This option should be used cautiously because duplicate evaluation records may then remain undetected.

## 7. Mathematical definitions

Let $N$ denote the number of represented physical cells.

For cell $i$, let $n_i$ be its number of evaluation records, $y_{ij}$ the observed capacity for record $j$, and $\hat{y}_{ij}^{(m)}$ the prediction from model branch $m$.

### 7.1 Within-cell mean absolute error

The MAE for cell $i$ under model branch $m$ is:

$$
E_i^{(m)}
=
\frac{1}{n_i}
\sum_{j=1}^{n_i}
\left|y_{ij}-\hat{y}_{ij}^{(m)}\right|
$$

### 7.2 Record-weighted MAE

Each evaluation record receives equal weight:

$$
L_{\mathrm{record}}^{(m)}
=
\frac{\sum_{i=1}^{N}n_i E_i^{(m)}}
{\sum_{i=1}^{N}n_i}
$$

### 7.3 Cell-equally weighted MAE

Each physical cell receives equal weight:

$$
L_{\mathrm{cell}}^{(m)}
=
\frac{1}{N}
\sum_{i=1}^{N}E_i^{(m)}
$$

### 7.4 Paired error increments

For each cell, define the MAE change associated with adding capacity history:

$$
d_i
=
E_i^{(\mathrm{history})}
-
E_i^{(\mathrm{baseline})}
$$

The record-weighted increment is:

$$
\Delta_{\mathrm{record}}
=
\frac{\sum_{i=1}^{N}n_i d_i}
{\sum_{i=1}^{N}n_i}
$$

The cell-equally weighted increment is:

$$
\Delta_{\mathrm{cell}}
=
\frac{1}{N}
\sum_{i=1}^{N}d_i
$$

Under this sign convention:

- A negative increment indicates lower error with capacity history.
- A positive increment indicates higher error with capacity history.
- A zero increment indicates no aggregate MAE change under the corresponding evaluation unit.

### 7.5 Evaluation-unit sign reversal

A sign reversal occurs when the two increments have opposite nonzero signs:

$$
\Delta_{\mathrm{record}}
\cdot
\Delta_{\mathrm{cell}}
< 0
$$

The implementation uses a small numerical tolerance to avoid treating floating-point rounding effects as sign reversals.

A sign reversal is descriptive and does not, by itself, establish statistical significance.

### 7.6 Exact weighting identity

Let the covariance and mean be defined across the represented physical cells, with each cell receiving equal weight.

Then:

$$
\Delta_{\mathrm{record}}
-
\Delta_{\mathrm{cell}}
=
\frac{
\operatorname{Cov}_{\mathrm{cells}}(n_i,d_i)
}{
\operatorname{Mean}_{\mathrm{cells}}(n_i)
}
$$

This identity uses population covariance with divisor $N$.

It is an exact arithmetic relationship for the evaluated records. It shows how the difference between aggregation strategies depends on the association between cell-level observation counts and paired error increments.

It does not establish that observation counts causally determine prediction error.

### 7.7 Interpretation

Record-weighted and cell-equally weighted MAEs answer different evaluation questions.

The toolkit reports both quantities without automatically selecting a preferred estimator or weighting strategy.

Statistical inference requires a separate uncertainty analysis appropriate to the data hierarchy.

## 8. Output files

A successful command generates three files in the chosen output directory.

| File | Content |
|---|---|
| `summary.json` | Aggregate MAEs, increments, reversal indicator, counts, and weighting-identity terms |
| `per_cell.csv` | Per-cell record counts, model errors, and paired increments |
| `record_counts.csv` | Frequency distribution of record counts across cells |

Example:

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

These output files support independent inspection of the paired evaluation results.

## 9. Automated tests

Run the test suite from the repository root:

```bash
python -m unittest discover -s tests -v
```

The tests cover numerical identities, sign-reversal cases, unit conversion, input validation, duplicate identifiers, missing values, and KIT-derived reference predictions.

Passing the test suite verifies the tested software behavior in the execution environment. It does not independently establish that the original prediction models were trained without leakage or that the reported effects generalize to other datasets.

## 10. Data sources and provenance

### 10.1 KIT battery aging dataset

The example predictions are derived from the publicly available KIT Luh–Blank lithium-ion battery aging dataset.

Original dataset:

https://doi.org/10.35097/1969

The example CSV files contain derived research prediction records, not newly collected experimental measurements.

Users should acknowledge the original dataset and comply with its applicable reuse conditions.

### 10.2 Stanford external dataset

The associated research also uses an independently collected Stanford battery aging dataset.

Original repository:

https://doi.org/10.17605/OSF.IO/J2SN4

The current public `weighting-audit` repository does not include Stanford raw measurements or the complete Stanford external-validation workflow.

The Stanford analysis addresses a future-capacity forecasting task. It is not independent replication of the retrospective KIT weighting reversal.

## 11. Reproducibility scope

The current public repository supports:

1. Installation of the evaluation toolkit.
2. Execution of automated software tests.
3. Reproduction of selected KIT paired-evaluation metrics from the bundled prediction examples.
4. Inspection of record-weighted and cell-equally weighted error aggregation.
5. Verification of the covariance-based weighting identity.

The public repository does not currently contain the complete workflows for:

- Reconstruction from raw KIT measurement files.
- Original model training and hyperparameter selection.
- Full hierarchical resampling and model refitting.
- Stanford raw-data reconstruction and future-capacity forecasting.
- Generation of all manuscript figures and supplementary analyses.

The availability of an evaluation tool should not be confused with full end-to-end reproduction of the associated research.

## 12. Limitations

The following limitations apply:

- Results depend on the supplied predictions and evaluated population.
- A sign reversal is not a statistical significance test.
- The tool does not verify training–test separation.
- The tool does not infer causes of missing or unequal observations.
- The tool does not perform causal analysis or model training.
- The tool does not establish universal generalization across batteries, chemistries, or laboratories.
- The tool does not support operational battery safety decisions.

Where inference is required, repeated measurements within cells and dependence among cells sharing experimental conditions should be considered explicitly.

## 13. Repository structure

```text
weighting-audit/
├── weighting_audit/
│   ├── __init__.py
│   ├── core.py
│   └── cli.py
├── tests/
├── examples/
├── README.md
├── README_中文.md
├── pyproject.toml
├── LICENSE
└── .gitignore
```

The `weighting_audit/` directory contains the reusable Python implementation.

The `tests/` directory contains automated checks.

The `examples/` directory contains selected KIT-derived prediction records.

This repository is maintained separately from the complete manuscript-production and raw-data-processing archive.

## 14. License

The newly authored software code is made available under the MIT License. See [LICENSE](LICENSE).

This software license does not replace the licenses, attribution requirements, or redistribution restrictions applicable to upstream third-party data.

## 15. Authors and correspondence

**Jialong Zhou and Long Lin**

Corresponding author: Long Lin

Email: linlongprofessor@outlook.com

## 16. Citation and release status

The public repository is available at:

https://github.com/suxvuw-regzu2-sivfIm/weighting-audit

A versioned GitHub Release and Zenodo software archive are planned for version `v0.1.1`.

The permanent DOI and archived software citation will be added only after Zenodo has created the corresponding record.

No software DOI is claimed at this stage.
