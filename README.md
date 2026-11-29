
# weighting-audit

**Version 0.1.2 | Evaluation-unit sensitivity auditing for battery capacity prediction**

[English](README.md) | [简体中文](README_中文.md)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24642344.svg)](https://doi.org/10.5281/zenodo.24642344)

## 1. Overview

`weighting-audit` is an open-source Python toolkit for examining how the choice of evaluation unit affects comparisons of battery capacity prediction models.

The toolkit accepts paired predictions for the same evaluation records:

- **Baseline:** predictions without measured capacity history.
- **History:** predictions incorporating previously measured capacity history.

It calculates record-weighted and cell-equally weighted mean absolute errors (MAEs), reports paired error increments, and detects sign reversals between evaluation units.

The toolkit is model-agnostic. It evaluates supplied predictions without training or optimizing the underlying models.

## 2. Repository, version, and DOI

| Item | Information |
|---|---|
| Software | weighting-audit |
| Current release | v0.1.2 |
| GitHub repository | [weighting-audit](https://github.com/suxvuw-regzu2-sivfIm/weighting-audit) |
| GitHub Release | [v0.1.2](https://github.com/suxvuw-regzu2-sivfIm/weighting-audit/releases/tag/v0.1.2) |
| Zenodo version DOI | [10.5281/zenodo.24642344](https://doi.org/10.5281/zenodo.24642344) |
| Python requirement | 3.10 or newer |
| Software license | MIT |
| Automated testing | Python 3.10, 3.11, and 3.12 |

The version-specific DOI identifies the archived v0.1.2 software release.

The previous version, v0.1.1, remains available through [GitHub](https://github.com/suxvuw-regzu2-sivfIm/weighting-audit/releases/tag/v0.1.1) and [Zenodo](https://doi.org/10.5281/zenodo.24641678).

Version 0.1.2 addresses public test-fixture and documentation issues and adds continuous integration checks.

## 3. Research motivation

Longitudinal battery aging datasets contain repeated observations from multiple physical cells. Individual cells may contribute unequal numbers of evaluation records because of differences in experimental schedules, aging duration, or data availability.

Two common error aggregation strategies therefore answer different evaluation questions.

**Record-weighted evaluation** assigns equal weight to each evaluated record. Cells with more records contribute more heavily to the aggregate error.

**Cell-equally weighted evaluation** first calculates an error for each physical cell and then averages across cells. Every represented cell receives equal weight.

When the effect of adding capacity history differs across cells, these evaluation units can produce opposite conclusions about the apparent benefit of that input.

The toolkit reports both evaluation units and makes such sensitivity measurable and reproducible.

Neither weighting scheme is assumed to be universally preferable.

## 4. Main features

The toolkit provides:

- Record-weighted MAE for both prediction branches.
- Cell-equally weighted MAE for both prediction branches.
- Paired error increments after incorporating capacity history.
- Evaluation-unit sign-reversal detection.
- Per-cell error and observation-count summaries.
- Verification of an exact weighting identity.
- Capacity-unit conversion between Ah, mAh, and uAh.
- Required-column and duplicate-record validation.
- Configurable handling of missing observations.
- Machine-readable JSON and CSV outputs.
- Automated tests and KIT-derived prediction examples.

The software performs post-hoc evaluation only. Model training, hyperparameter selection, statistical confidence intervals, and causal inference are outside its core functionality.

## 5. Installation

### 5.1 Requirements

Python 3.10 or newer is required.

The core dependencies are NumPy and pandas. Optional dependencies support testing, plotting, and statistical analysis.

### 5.2 Clone the repository

```bash
git clone https://github.com/suxvuw-regzu2-sivfIm/weighting-audit.git
cd weighting-audit
```

### 5.3 Create a virtual environment

On macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 5.4 Install the toolkit

Core installation:

```bash
python -m pip install -e .
```

Installation with optional dependencies:

```bash
python -m pip install -e ".[test,plot,statistics]"
```

### 5.5 Verify installation

```bash
weighting-audit --version
weighting-audit --help
```

Expected version output:

```text
weighting-audit 0.1.2
```

## 6. Reproduce the example evaluations

The repository includes paired prediction examples derived from the public KIT battery aging dataset.

The primary examples contain 3,744 evaluation records representing 228 physical battery cells.

### 6.1 Random forest

Run:

```bash
weighting-audit examples/kit_rf_primary_3744.csv --out audit_results/rf
```

Expected MAEs, rounded to two decimal places:

| Evaluation metric | Without history | With history |
|---|---:|---:|
| Record-weighted MAE (mAh) | 59.97 | 45.34 |
| Cell-equally weighted MAE (mAh) | 58.75 | 87.29 |

Including capacity history decreases record-weighted MAE but increases cell-equally weighted MAE.

Expected diagnostic message:

```text
SIGN REVERSAL
```

### 6.2 Ridge regression

Run:

```bash
weighting-audit examples/kit_ridge_primary_3744.csv --out audit_results/ridge
```

Expected MAEs, rounded to two decimal places:

| Evaluation metric | Without history | With history |
|---|---:|---:|
| Record-weighted MAE (mAh) | 130.64 | 53.46 |
| Cell-equally weighted MAE (mAh) | 132.65 | 93.74 |

For these Ridge predictions, including capacity history decreases MAE under both evaluation units.

Expected diagnostic message:

```text
No sign reversal
```

These comparisons describe the supplied prediction records. They do not imply that all random forests exhibit sign reversals or that Ridge regression is inherently immune to them.

## 7. Input format and command-line options

Each input CSV row represents one paired evaluation record.

The default columns are:

| Column | Description |
|---|---|
| `record_key` | Unique evaluation-record identifier |
| `cell` | Physical battery-cell identifier |
| `q_Ah` | Observed capacity |
| `baseline_Ah` | Prediction without capacity history |
| `history_Ah` | Prediction with capacity history |

Both prediction branches must refer to the same observations and prediction target.

### 7.1 Custom column names

```bash
weighting-audit predictions.csv \
  --cell battery_id \
  --truth measured_capacity \
  --baseline prediction_without_history \
  --history prediction_with_history \
  --record sample_id \
  --out audit_results/custom
```

### 7.2 Capacity units

Supported input units are `Ah`, `mAh`, and `uAh`. Output errors are reported in mAh.

For values measured in mAh:

```bash
weighting-audit predictions.csv \
  --truth-unit mAh \
  --baseline-unit mAh \
  --history-unit mAh \
  --out audit_results/mah
```

The program converts values according to the declared units. It cannot independently determine whether the source unit labels are correct.

### 7.3 Missing observations

By default, missing or nonfinite required values produce an error.

To remove incomplete paired records:

```bash
weighting-audit predictions.csv \
  --missing drop \
  --out audit_results/complete_pairs
```

Rows are excluded from both prediction branches together. The number of excluded records is reported.

Such exclusions change the evaluation population and should be disclosed in research applications.

### 7.4 Record identifiers

Duplicate record identifiers are rejected when identifier checking is enabled.

If no reliable record identifier is available:

```bash
weighting-audit predictions.csv \
  --record none \
  --out audit_results/no_record_id
```

Disabling this check reduces protection against accidental record duplication.

## 8. Mathematical definitions

Let the number of represented physical cells be denoted by $N$.

For cell $i$, let $n_i$ be the number of evaluation records, $y_{ij}$ the observed capacity of record $j$, and $\hat{y}_{ij}^{(m)}$ the prediction from model branch $m$.

The model branch is either the baseline or the history model.

### 8.1 Within-cell mean absolute error

The mean absolute error for cell $i$ under model branch $m$ is:

```math
E_i^{(m)} = \frac{1}{n_i}\sum_{j=1}^{n_i}\left|y_{ij}-\hat{y}_{ij}^{(m)}\right|
```

### 8.2 Record-weighted MAE

Each evaluation record receives equal weight:

```math
L_{\mathrm{record}}^{(m)} = \frac{\sum_{i=1}^{N}n_i E_i^{(m)}}{\sum_{i=1}^{N}n_i}
```

Cells with more records have greater influence on this metric.

### 8.3 Cell-equally weighted MAE

Each represented physical cell receives equal weight:

```math
L_{\mathrm{cell}}^{(m)} = \frac{1}{N}\sum_{i=1}^{N}E_i^{(m)}
```

### 8.4 Paired error increments

Define the change in within-cell MAE after including capacity history:

```math
d_i = E_i^{(\mathrm{history})} - E_i^{(\mathrm{baseline})}
```

The record-weighted error increment is:

```math
\Delta_{\mathrm{record}} = \frac{\sum_{i=1}^{N}n_i d_i}{\sum_{i=1}^{N}n_i}
```

The cell-equally weighted error increment is:

```math
\Delta_{\mathrm{cell}} = \frac{1}{N}\sum_{i=1}^{N}d_i
```

Under this sign convention:

- A negative increment indicates lower MAE with capacity history.
- A positive increment indicates higher MAE with capacity history.
- A zero increment indicates no aggregate MAE change under the corresponding evaluation unit.

### 8.5 Evaluation-unit sign reversal

A sign reversal occurs when the two increments have opposite nonzero signs:

```math
\Delta_{\mathrm{record}}\cdot\Delta_{\mathrm{cell}} < 0
```

The implementation applies a small numerical tolerance to avoid classifying floating-point rounding effects as meaningful sign reversals.

A sign reversal is a descriptive result, not a statistical significance test.

### 8.6 Exact weighting identity

Define the mean number of records per cell:

```math
\bar{n} = \frac{1}{N}\sum_{i=1}^{N}n_i
```

Define the mean cell-level error increment:

```math
\bar{d} = \frac{1}{N}\sum_{i=1}^{N}d_i
```

Define the population covariance term across cells:

```math
C_{nd} = \frac{1}{N}\sum_{i=1}^{N}(n_i-\bar{n})(d_i-\bar{d})
```

The difference between the two aggregate increments satisfies the exact identity:

```math
\Delta_{\mathrm{record}}-\Delta_{\mathrm{cell}} = \frac{C_{nd}}{\bar{n}}
```

The covariance term uses divisor $N$, rather than $N-1$.

This is an exact arithmetic identity for the evaluated records. It shows that the difference between aggregation strategies depends on the association between cell-level record counts and cell-level error increments.

It does not establish that observation frequency causally determines prediction error.

### 8.7 Interpretation

Record-weighted and cell-equally weighted evaluations answer different questions.

The toolkit reports both quantities without automatically selecting a preferred model or aggregation strategy.

Formal statistical inference requires an uncertainty analysis appropriate to the dependence structure of the data.

## 9. Output files

Each successful execution creates three files in the selected output directory.

| File | Content |
|---|---|
| `summary.json` | Aggregate MAEs, increments, counts, reversal status, and weighting statistics |
| `per_cell.csv` | Per-cell record counts and paired prediction errors |
| `record_counts.csv` | Distribution of record counts across physical cells |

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

## 10. Automated testing

Run the tests from the repository root:

```bash
python -m unittest discover -s tests -v
```

Tests cover error aggregation, sign reversals, numerical identities, unit conversion, missing observations, duplicate record identifiers, input validation, and reference examples.

GitHub Actions successfully completed its configured test jobs on Python 3.10, 3.11, and 3.12 for the v0.1.2 release.

Passing software tests does not independently validate the original model-training pipeline or establish transferability to other battery datasets.

## 11. Data provenance

### 11.1 KIT battery aging dataset

The example predictions are derived from the public KIT Luh–Blank battery aging dataset.

Original dataset DOI:

https://doi.org/10.35097/1969

The bundled prediction files are derived research records, not newly collected experimental measurements.

### 11.2 Stanford external dataset

The associated research also uses an independently collected Stanford battery aging dataset.

Original dataset:

https://doi.org/10.17605/OSF.IO/J2SN4

The public toolkit does not bundle Stanford raw measurements or the complete external-validation workflow.

The Stanford future-capacity forecasting analysis is a distinct task and does not independently replicate the retrospective KIT weighting reversal.

For further information on source attribution and data licensing, see [DATA_PROVENANCE.md](DATA_PROVENANCE.md).

## 12. Reproducibility scope

The public repository supports:

1. Installing and running the evaluation toolkit.
2. Executing automated software tests.
3. Reproducing selected KIT paired MAE comparisons from bundled prediction examples.
4. Inspecting per-cell errors and observation-count distributions.
5. Verifying the exact weighting identity.

The public repository does not currently provide complete workflows for:

- Raw KIT measurement reconstruction.
- Original model training and hyperparameter selection.
- Full hierarchical resampling and model refitting.
- Stanford raw-data reconstruction and external prediction.
- Generating all manuscript figures and supplementary analyses.

The toolkit should therefore not be described as a complete end-to-end reproducibility archive for the associated research.

## 13. Limitations

- Outputs depend on the supplied prediction records.
- A sign reversal does not independently establish statistical significance.
- The toolkit does not verify that prediction models were trained without data leakage.
- Observation-count associations do not establish causal mechanisms.
- The reported findings are not automatically generalizable across battery chemistries or laboratories.
- The toolkit does not provide operational battery-safety decisions.

Statistical inference should account for repeated observations within cells and dependencies among cells sharing experimental conditions.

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

The authors' original software code is released under the [MIT License](LICENSE).

Third-party datasets remain subject to their original licenses, attribution requirements, and redistribution conditions.

**Authors:** Jialong Zhou and Long Lin

## 16. Software citation

For research using this software release, cite:

Zhou, J., and Lin, L. (2026). *weighting-audit: Evaluation-unit sensitivity auditing for battery capacity prediction* (Version 0.1.2) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.24642344

Fixed GitHub release:

https://github.com/suxvuw-regzu2-sivfIm/weighting-audit/releases/tag/v0.1.2

The version-specific DOI is preferred for reproducible analyses associated with this software release.
