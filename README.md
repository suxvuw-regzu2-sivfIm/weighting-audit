# weighting-audit v0.1.1

**Evaluation-unit sensitivity auditing for battery health prediction**

`weighting-audit` is a Python toolkit for comparing two sets of paired predictions evaluated on the same battery records: a baseline model without capacity history and a model using capacity history.

It calculates record-weighted and cell-equally weighted mean absolute errors (MAEs) and identifies cases in which the direction of the estimated improvement changes between these two evaluation units.

## Repository status

- Public source repository: https://github.com/suxvuw-regzu2-sivfIm/weighting-audit
- Software version: 0.1.1
- GitHub Release: pending
- Zenodo DOI: pending
- Code license: MIT

## Installation

Requirements: Python 3.10 or newer.

```bash
git clone https://github.com/suxvuw-regzu2-sivfIm/weighting-audit.git
cd weighting-audit
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[test,plot,statistics]"
```

## Run the examples

Run the primary random-forest comparison:

```bash
weighting-audit examples/kit_rf_primary_3744.csv --out audit_results/rf
```

Run the Ridge comparison:

```bash
weighting-audit examples/kit_ridge_primary_3744.csv --out audit_results/ridge
```

The primary example contains 3,744 paired records from 228 battery cells.

| Model | Metric | Without history | With history |
|---|---|---:|---:|
| Random forest | Record MAE (mAh) | 59.97 | 45.34 |
| Random forest | Cell-equal MAE (mAh) | 58.75 | 87.29 |
| Ridge | Record MAE (mAh) | 130.64 | 53.46 |
| Ridge | Cell-equal MAE (mAh) | 132.65 | 93.74 |

The random-forest example exhibits a sign reversal between evaluation units. The Ridge example shows improvement under both metrics.

## Method

For cell \(i\), let \(n_i\) be its number of evaluated records and let \(d_i\) denote the difference between the history-model MAE and the baseline-model MAE.

The toolkit calculates:

- Record-weighted error increment: \(\sum_i n_i d_i / \sum_i n_i\)
- Cell-equally weighted error increment: \(\sum_i d_i / N\)

A negative increment indicates lower error after including capacity history. A positive increment indicates higher error.

Both weighting schemes are valid for different evaluation questions. A sign-reversal warning is descriptive and should not be interpreted as a statistical significance test.

## Input format

The default CSV columns are:

- `record_key`: unique evaluation record identifier
- `cell`: physical battery-cell identifier
- `q_Ah`: observed capacity
- `baseline_Ah`: prediction without capacity history
- `history_Ah`: prediction with capacity history

Run `weighting-audit --help` for additional column, missing-value and unit options.

## Automated tests

Run:

```bash
python -m unittest discover -s tests -v
```

The tests cover numerical consistency, sign reversal, input validation, missing observations, duplicate record keys, unit conversion and reference battery evaluation examples.

## Data provenance

The example predictions are derived from the public KIT Luh–Blank battery aging dataset, DOI: https://doi.org/10.35097/1969.

The example CSVs contain previously generated research prediction results. They are not newly collected experimental measurements.

The MIT license covers the authors' software code. Attribution and applicable upstream rights for third-party source data remain separate.

## Scope and limitations

This public repository currently provides the reusable evaluation toolkit, automated tests and selected KIT-derived prediction examples.

It supports reproduction of the reported paired evaluation metrics from those example predictions. It does **not** currently include the complete raw-data reconstruction, model-training, hierarchical resampling or Stanford external-validation pipeline.

The toolkit does not train prediction models, detect data leakage, establish causal explanations for missing observations or demonstrate that either evaluation unit is universally preferable.

## Authors

Jialong Zhou and Long Lin

Correspondence: linlongprofessor@outlook.com

## Citation

The archived software citation and DOI will be added after the official versioned release on Zenodo.
