# weighting-audit

**Version 0.1.1 — Evaluation-unit sensitivity auditing for battery health prediction**

`weighting-audit` is an open-source Python toolkit for auditing how evaluation-unit choices affect comparisons between battery capacity prediction models.

The tool compares paired predictions from two previously fitted models evaluated on the same held-out records: a baseline without measured capacity history and a model incorporating capacity history.

It reports both record-weighted and cell-equally weighted mean absolute errors (MAEs), quantifies the change in error associated with capacity-history inputs, and identifies cases in which the direction of the comparison reverses between evaluation units.

The toolkit is model-agnostic: it operates on supplied prediction records and does not require retraining the underlying prediction models.

## 1. Repository and release status

| Item | Information |
|---|---|
| Software | weighting-audit |
| Version | 0.1.1 |
| Repository | https://github.com/suxvuw-regzu2-sivfIm/weighting-audit |
| Source availability | Public |
| Programming language | Python |
| Required Python version | 3.10 or newer |
| Software license | MIT |
| GitHub Release | Pending |
| Zenodo DOI | Pending |

The source code is publicly accessible. A versioned GitHub Release and a permanent Zenodo software archive will be added after the release review is completed.

**This repository is a research evaluation tool, not a new battery capacity prediction model.**

## 2. Research motivation

Battery health prediction datasets commonly contain repeated observations from multiple physical cells. Individual cells may contribute different numbers of evaluation records because of experimental schedules, observation duration, or data availability.

Consequently, two commonly used error aggregation strategies answer different questions.

**Record-weighted evaluation** gives equal weight to each evaluated record. Cells with more observations contribute more heavily to the final metric.

**Cell-equally weighted evaluation** first calculates an error for each physical cell and then averages across cells. Every represented cell receives equal weight, regardless of its number of observations.

When the effect of an additional model input varies across cells, these evaluation units can produce different conclusions about whether that input improves predictive performance.

`weighting-audit` makes this sensitivity measurable, transparent, and reproducible.

Neither aggregation strategy is assumed to be universally preferable. Its appropriateness depends on the intended evaluation population and scientific question.

## 3. Main features

The toolkit provides:

- Record-weighted MAE for both prediction branches.
- Cell-equally weighted MAE for both prediction branches.
- Paired error differences associated with the capacity-history input.
- Detection of evaluation-unit sign reversals.
- Per-cell record counts and error summaries.
- An exact covariance-based decomposition of the difference between aggregation strategies.
- Validation of paired sample identifiers and required input columns.
- Explicit conversion between Ah, mAh, and uAh.
- Configurable handling of missing or nonfinite observations.
- Machine-readable JSON and CSV outputs.
- Automated tests and reproducible example predictions.

The tool is designed for post-hoc evaluation of supplied predictions. It does not perform model selection, training, hyperparameter optimization, or experimental data acquisition.

## 4. Installation

### 4.1 Requirements

Python 3.10 or newer is required.

The core package uses NumPy and pandas. Optional dependencies support testing, plotting, and statistical analysis.

### 4.2 Clone the repository

```bash
git clone https://github.com/suxvuw-regzu2-sivfIm/weighting-audit.git
cd weighting-audit
```

### 4.3 Create a virtual environment

For macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 4.4 Install the toolkit

For the core command-line tool:

```bash
python -m pip install -e .
```

For the toolkit and optional testing, plotting, and statistical dependencies:

```bash
python -m pip install -e ".[test,plot,statistics]"
```

Verify the installation:

```bash
weighting-audit --version
```

Expected version:

```text
weighting-audit 0.1.1
```

View the available options:

```bash
weighting-audit --help
```

## 5. Quick start

The repository contains paired prediction examples derived from the public KIT battery aging dataset.

The two primary examples correspond to the evaluation comparisons reported in the associated battery-health research.

### 5.1 Random forest example

```bash
weighting-audit examples/kit_rf_primary_3744.csv --out audit_results/rf
```

Expected results, rounded to two decimal places:

| Evaluation metric | Without history | With history |
|---|---:|---:|
| Record-weighted MAE (mAh) | 59.97 | 45.34 |
| Cell-equally weighted MAE (mAh) | 58.75 | 87.29 |

The record-weighted MAE decreases after including capacity history, whereas the cell-equally weighted MAE increases.

The tool therefore reports:

```text
SIGN REVERSAL
```

### 5.2 Ridge regression example

```bash
weighting-audit examples/kit_ridge_primary_3744.csv --out audit_results/ridge
```

Expected results, rounded to two decimal places:

| Evaluation metric | Without history | With history |
|---|---:|---:|
| Record-weighted MAE (mAh) | 130.64 | 53.46 |
| Cell-equally weighted MAE (mAh) | 132.65 | 93.74 |

For Ridge regression, including capacity history reduces MAE under both evaluation units.

The tool therefore reports:

```text
No sign reversal
```

These two examples demonstrate that evaluation-unit sensitivity can depend on the supplied prediction model and the distribution of its errors across cells.

They do not establish that any particular model class must exhibit or avoid a sign reversal.

### 5.3 Example population

The primary KIT examples contain:

| Property | Value |
|---|---:|
| Evaluation records | 3,744 |
| Physical battery cells | 228 |
| Models illustrated | Random forest and Ridge regression |
| Evaluation units | Records and physical cells |
| Error unit | mAh |

The files contain previously generated prediction records. They are not newly collected experimental measurements.

## 6. Input data format

The tool accepts a CSV file containing one row per paired evaluation record.

The default required columns are:

| Column | Description |
|---|---|
| `record_key` | Unique identifier for an evaluation record |
| `cell` | Physical battery-cell identifier |
| `q_Ah` | Measured capacity |
| `baseline_Ah` | Prediction without capacity history |
| `history_Ah` | Prediction with capacity history |

The example datasets may also contain descriptive columns such as `condition`, `age_type`, and `model`. These are not required for the core evaluation calculation.

**Important requirements:**

1. Both prediction branches must correspond to the same observations and target definition.
2. Evaluation records should represent appropriately held-out predictions.
3. Physical-cell identities must remain consistent across records.
4. Capacity units must be specified correctly.
5. Record identifiers should be unique within the input file.

The tool does not independently verify that the supplied predictions were generated without training–test leakage.

### 6.1 Custom column names

If your CSV uses different column names, specify them explicitly:

```bash
weighting-audit predictions.csv \
  --cell battery_id \
  --truth actual_capacity \
  --baseline prediction_without_history \
  --history prediction_with_history \
  --record sample_id \
  --out audit_results/custom
```

### 6.2 Capacity units

Supported input units are:

- `Ah`
- `mAh`
- `uAh`

The output MAE and error differences are reported in mAh.

For example, if measured capacities and predictions are expressed in mAh:

```bash
weighting-audit predictions.csv \
  --truth-unit mAh \
  --baseline-unit mAh \
  --history-unit mAh \
  --out audit_results/mah_example
```

Each column may be assigned its own supported capacity unit.

The software cannot reliably infer incorrectly declared units from numerical values alone.

### 6.3 Missing observations

By default, missing or nonfinite required values cause an error.

To remove incomplete rows from both prediction branches simultaneously:

```bash
weighting-audit predictions.csv \
  --missing drop \
  --out audit_results/complete_pairs
```

The number of excluded rows is reported.

Removing rows changes the evaluated population; such exclusions should therefore be reported and justified in scientific analyses.

### 6.4 Unique record identifiers

The default record identifier is `record_key`.

When no stable record identifier exists, the check can be disabled using:

```bash
weighting-audit predictions.csv \
  --record none \
  --out audit_results/no_record_id
```

Disabling this check reduces the software's ability to identify duplicate evaluation records and should be avoided when reliable identifiers are available.

## 7. Mathematical definition

Let \(N\) denote the number of evaluated physical cells.

For cell \(i\), let \(n_i\) be the number of evaluated records, \(y_{ij}\) the measured capacity for record \(j\), and \(\hat{y}_{ij}^{(m)}\) the prediction from model branch \(m\).

The within-cell MAE is:

$$
E_i^{(m)}
=
\frac{1}{n_i}
\sum_{j=1}^{n_i}
\left|
y_{ij}-\hat{y}_{ij}^{(m)}
\right|.
$$

The record-weighted MAE is:

$$
L_{\mathrm{record}}^{(m)}
=
\frac{\sum_{i=1}^{N} n_i E_i^{(m)}}
{\sum_{i=1}^{N} n_i}.
$$

The cell-equally weighted MAE is:

$$
L_{\mathrm{cell}}^{(m)}
=
\frac{1}{N}
\sum_{i=1}^{N} E_i^{(m)}.
$$

For each cell, define the error increment after adding capacity history:

$$
d_i
=
E_i^{(\mathrm{history})}
-
E_i^{(\mathrm{baseline})}.
$$

The corresponding aggregate increments are:

$$
\Delta_{\mathrm{record}}
=
L_{\mathrm{record}}^{(\mathrm{history})}
-
L_{\mathrm{record}}^{(\mathrm{baseline})}
=
\frac{\sum_i n_i d_i}{\sum_i n_i},
$$

and

$$
\Delta_{\mathrm{cell}}
=
L_{\mathrm{cell}}^{(\mathrm{history})}
-
L_{\mathrm{cell}}^{(\mathrm{baseline})}
=
\frac{1}{N}\sum_i d_i.
$$

Under this sign convention:

- A negative increment indicates lower MAE with capacity history.
- A positive increment indicates higher MAE with capacity history.
- An increment close to zero indicates little change at the corresponding evaluation unit.

### 7.1 Evaluation-unit sign reversal

A sign reversal occurs when the two aggregate increments have opposite nonzero signs:

$$
\Delta_{\mathrm{record}}
\Delta_{\mathrm{cell}}
< 0.
$$

The implementation applies a small numerical tolerance to avoid classifying floating-point noise as a substantive sign difference.

A sign reversal is a property of the supplied predictions and evaluation population. It is not, by itself, a statistical significance test.

### 7.2 Exact weighting identity

Let the mean and covariance be calculated equally across the \(N\) represented cells.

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
}.
$$

This identity shows that the difference between aggregation strategies is determined by the association between each cell's record count and its error increment.

It is an exact arithmetic relationship for the evaluated records, not evidence that record counts causally determine model errors.

## 8. Output files

Each successful command-line run generates three files in the specified output directory.

| File | Contents |
|---|---|
| `summary.json` | Overall MAEs, error increments, record and cell counts, reversal status, and weighting identity |
| `per_cell.csv` | Per-cell record counts, baseline MAE, history MAE, and paired error increment |
| `record_counts.csv` | Distribution of the number of evaluated records per cell |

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

These files can be used for independent inspection, descriptive analysis, and figure preparation.

## 9. Automated tests

The repository includes automated tests for the evaluation calculations and input validation.

Run the tests from the repository root:

```bash
python -m unittest discover -s tests -v
```

The tests address cases including:

- Known evaluation-unit sign reversals.
- Comparisons without a sign reversal.
- Equal-record-count cases.
- Consistency of the weighting identity.
- Input column validation.
- Missing or nonfinite values.
- Duplicate record identifiers.
- Capacity unit conversion.
- Invalid absolute capacities.
- Reference KIT prediction examples.

A successful local test run validates the tested software behavior in that environment. It does not independently validate all aspects of the underlying model-training or experimental-data pipelines.

## 10. Public data and provenance

### 10.1 KIT battery aging dataset

The primary example predictions were derived from the publicly available KIT Luh–Blank lithium-ion battery aging dataset.

Original dataset:

https://doi.org/10.35097/1969

The source contains measurements from commercial NMC/C–SiO lithium-ion cells subjected to different aging conditions.

The example prediction files are derived analytical records associated with the authors' research. They should not be described as independent experimental datasets.

Users should consult and comply with the original dataset's attribution and reuse requirements.

### 10.2 Stanford external dataset

The associated research also examines a separately collected Stanford battery aging dataset:

https://doi.org/10.17605/OSF.IO/J2SN4

**The current public toolkit repository does not bundle the Stanford raw dataset or its complete external-validation workflow.**

The Stanford analysis addresses a distinct future-capacity forecasting task. It should not be interpreted as independent replication of the KIT retrospective weighting reversal.

### 10.3 Scope of reproducibility

The current repository supports:

- Installation and testing of the evaluation toolkit.
- Calculation of the reported paired evaluation metrics from selected KIT-derived prediction files.
- Inspection of per-cell aggregation and sign-reversal behavior.

The current repository does **not** provide full end-to-end reproduction of:

- Raw KIT measurement extraction and reconstruction.
- Training of the original prediction models.
- Complete hierarchical resampling and refitting.
- Stanford raw-data processing and external forecasting experiments.
- All manuscript figures and supplementary analyses.

These activities require additional research workflows and, where applicable, the original publicly released datasets.

The scope of this repository should not be confused with the scope of the full associated research project.

## 11. Limitations and appropriate interpretation

`weighting-audit` is an evaluation utility. It does not establish that a specific model is intrinsically superior across all populations.

In particular:

1. The reported results depend on the supplied predictions and evaluation records.
2. A change in evaluation unit changes the quantity being summarized.
3. A sign reversal is descriptive and does not automatically imply statistical significance.
4. The software does not assess model-training leakage or validation-split integrity.
5. The software does not determine why particular cells have fewer observations.
6. The software does not provide causal explanations for associations between record counts and model errors.
7. The software does not establish universal transferability across battery chemistries, datasets, or laboratories.
8. The software does not make battery safety or maintenance decisions.

For inferential conclusions, users should design uncertainty analyses that respect the relevant dependence structure, such as repeated measurements within cells and cells nested within experimental conditions.

## 12. Repository structure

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

The `weighting_audit/` directory contains the reusable software implementation.

The `tests/` directory contains automated checks.

The `examples/` directory contains selected derived prediction records for demonstrating the evaluation calculations.

The repository is intentionally separate from the full manuscript production and raw experimental data-processing archives.

## 13. License

The newly authored software source code is distributed under the MIT License. See [LICENSE](LICENSE).

The MIT software license does not supersede the licenses, attribution requirements, or redistribution restrictions of third-party datasets.

The KIT and Stanford source datasets remain subject to their respective original terms.

## 14. Authors and correspondence

**Jialong Zhou and Long Lin**

Corresponding author: Long Lin

Email: linlongprofessor@outlook.com

## 15. How to cite

The versioned software citation will be added after the GitHub Release and Zenodo archival record have been published.

Until an archived DOI is available, users may refer to the public source repository:

https://github.com/suxvuw-regzu2-sivfIm/weighting-audit

No DOI is claimed for the software at the present stage.

## 16. Development and release policy

Software releases should preserve agreement between:

- The published software version.
- The executable source code.
- The bundled test cases.
- The example predictions.
- The numerical values cited in the associated manuscript.
- The GitHub Release and archived software record.

Changes affecting numerical outputs should be documented and tested before a new version is released.

The current release target is **v0.1.1**.
