# weighting-audit v0.1.1 | paired evaluation of capacity-history inputs

A minimal Python tool for **post-hoc** auditing of *two fitted prediction branches on the same held-out records*: a branch without capacity history and a branch with history. It does **not** train models, test for data leakage, identify causes of missing observations, or choose a universally correct performance metric.

**Status:** tested local release candidate. **Not yet published** on GitHub, PyPI or Zenodo. No public DOI has been assigned.

## Output and interpretation

For each cell `i` with `n_i` records, define `E_i^base` and `E_i^hist` as within-cell MAEs, and `d_i = E_i^hist - E_i^base`. Positive `d_i` means history **increases** error.

- Record-weighted increment: `sum(n_i * d_i)/sum(n_i)`.
- Cell-equally weighted increment: `sum(d_i)/N_cells`.
- Sign reversal: the two increments have strictly opposite nonzero signs.
- Exact identity: `delta_record - delta_cell = Cov_cells(n_i,d_i) / mean_cells(n_i)` (population covariance).

Both estimands are legitimate for different questions. A reversal warning is *descriptive*, not a statistical significance test.

## Run on macOS (Python 3.10+)

```bash
unzip weighting-audit-v0.1.1.zip
cd weighting-audit-v0.1.1
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[test,plot,statistics]"
python -m unittest discover -s tests -v
weighting-audit examples/kit_rf_original_3744.csv --out audit_results/rf
weighting-audit examples/kit_ridge_original_3744.csv --out audit_results/ridge
weighting-audit examples/kit_rf_primary_3744.csv --out audit_results/rf_primary
```

For machines where pip cannot download build dependencies, install the prerequisites locally and run without installation:

```bash
PYTHONPATH=. python -m unittest discover -s tests -v
PYTHONPATH=. python -m weighting_audit.cli examples/kit_rf_original_3744.csv --out audit_results/rf
```

Use `--help` for column names and units. Default input columns:

| Column | Description |
| --- | --- |
| `record_key` | Unique, stable test record ID (required unless `--record none`) |
| `cell` | Physical cell identity |
| `q_Ah` | Measured capacity (actual target) |
| `baseline_Ah` | Held-out prediction without previous capacity |
| `history_Ah` | Matched held-out prediction using previous capacity |

Physical units are declared for **each** column via `--truth-unit`, `--baseline-unit`, and `--history-unit`. Valid units: `Ah`, `mAh`, and `uAh`; output always in mAh. Different units can be converted, but a mislabeled unit cannot be detected from numbers alone. Target labels and both model predictions **must refer to exactly the same sample and prediction target**. By default missing/nonfinite data or duplicate record keys cause a hard failure. `--missing drop` removes identical pairs from both arms and records the dropped-row count.

## Reproduce the paper's reported KIT audit

```bash
PYTHONPATH=. python research/refit_primary_omit_mode.py
PYTHONPATH=. python research/describe_and_plot.py
# optional, computationally longer: 100 model refits
PYTHONPATH=.:research BOOTSTRAP_REPS=100 python research/bootstrap_primary_omit_mode.py
```

Input derived from KIT's public Luh–Blank NMC/C-SiO dataset (original raw data DOI: 10.35097/1969). Data here are derived *research test vectors*, not newly collected measurements. The **package source code** may be licensed separately from the dataset. `examples/kit_*` files and `input/three_freq_24h_model_sample.csv` reproduce the authors' analysis and must retain the public source attribution and applicable upstream rights conditions.

`research/` scripts are included for article reproducibility; **the general-purpose API requires no fitting**, which makes it usable for other datasets. The reference fit uses `sklearn.RandomForestRegressor(n_estimators=96, min_samples_leaf=3, max_features=1.0, random_state=17)` and `StandardScaler + Ridge(alpha=1)`, outer leave-one-aging-mode-out, with mode/profile columns omitted from model inputs. Bootstrap resamples conditions within aging modes, cells within conditions, and refits both RF branches. Its percentile bounds reflect the observed KIT sampling hierarchy; they are not independent external validation.

## Tests, limitations, release gate

Tests cover: analytic sign reversal, equal-count identity, unit conversion, invalid data, missing paired rows, duplicate stable keys, negative absolute capacities, original KIT RF reproduction, Ridge counterexample, and mode/profile omitted RF replication. Inspect `test_report.txt` for the executed tests and `validation_manifest.json` for exact input/output checksums.

Before making a public release, authors should review provenance and licensing of the KIT-derived test vectors, confirm authorship and affiliations, run the test suite on macOS, and deposit a frozen version. **Do not replace a placeholder with an invented GitHub or Zenodo URL.**

## Consistency note for submitted paper

**Use `examples/kit_rf_primary_3744.csv` and `examples/kit_ridge_primary_3744.csv` for the revised paper Table 1.** Their outputs are from the newly executed omission refit and match the submitted results (RF 59.97→45.34 mAh record; 58.75→87.29 mAh cell). The older `kit_*_omit_mode_3744.csv` files preserve a separate archived omission run for sensitivity testing and can differ slightly with feature order / environment. Do not combine the archived predictions with the new 100-refit confidence intervals.


## Reconstruct and independently check the raw KIT records (optional)

Obtain the original public KIT release (DOI 10.35097/1969) separately and unpack the result-data files until the directory has `cfg/`, `cell_eocv2/` and `cell_eisv2/`. The raw archive is not bundled here. Then run:

```bash
python research/verify_raw_kit_reconstruction.py --data-root /path/to/KIT/unpacked --out output/raw_reconstruction
```

The script reconstructs the three-frequency capacity/EIS matches, requires prior capacity history, and compares all 3,744 stable keys and 14 essential numeric fields against the frozen model input. It does not regenerate the legacy analytical-subset annotation column.

## Stanford external validation

`external_validation/` includes the source capacity workbook, 50%-SOC EIS CSV bundle, prepared rows, analysis scripts and summary results from the previously validated OSF dataset (DOI 10.17605/OSF.IO/J2SN4). To reproduce the Stanford analysis with its packaged inputs:

```bash
cd external_validation
python scripts/01_build_stanford.py
bash run_external_validation.sh
```

The external study has a distinct next-check-up forecasting target. **Do not** interpret it as independent confirmation that the retrospective KIT weighting sign reversal reproduces. Reused Stanford observations follow the upstream license, independently of the MIT code license.

### Publication-stage checks

The corresponding author email is `linlongprofessor@outlook.com` in the accompanying manuscripts. Author contributions, financial support, competing-interest declarations, and final public repository accession must be verified by the submitting authors; a locally tested archive is not automatically a public repository release.

## Manuscript proof, figure typography and repository publication

The final author-review manuscripts are under `article/`. Figure 1 is generated by `research/plot_workflow.py` using a flat slate/terracotta palette, light strokes and no shadows; it is supplied as 500 dpi PNG, editable-text SVG, and vector PDF. Main-paper Table 3 includes KIT RF 46.94 mAh (record) and 109.97 mAh (cell); the original document already contained those values, which were reset for consistent rendering.

**Release gate:** The code is tested locally, but public GitHub and Zenodo identifiers have not been assigned. Do not publish an invented URL. Verify source-data redistribution rights and submit the author-approved article only after inserting a real GitHub release URL.

The manifest verifies the frozen archive; figures are generated deterministically under the same Matplotlib version. Different plotting-library versions may regenerate different figure bytes even when the plotted data are unchanged.
