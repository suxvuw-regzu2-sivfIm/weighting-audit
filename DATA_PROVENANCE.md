# Data provenance and reuse / 数据来源与再利用

## KIT example prediction records

- **Original source**: Matthias Luh and Thomas Blank (2024), *Comprehensive battery aging dataset: capacity and impedance fade measurements of a lithium-ion NMC/C-SiO cell [dataset – version 2: result data]*, Karlsruhe Institute of Technology. DOI: https://doi.org/10.35097/1969.
- **Upstream license**: Creative Commons Attribution 4.0 International (CC BY 4.0), as stated on the KIT RADAR dataset record: https://creativecommons.org/licenses/by/4.0/.
- **Changes**: the research authors selected eligible longitudinal check-ups, matched capacity and electrical observations, created derived model features, trained models using separately specified protocols, and saved the resulting *held-out predictions* for paired evaluation. These CSV files are **not raw measured data**, and the predictions should not be attributed to Luh and Blank as their model outputs.
- **Files included**: selected `examples/kit_*.csv` paired model-evaluation records. The primary manuscript comparison uses `kit_rf_primary_3744.csv` and `kit_ridge_primary_3744.csv`.
- **Reuse**: attribute the original KIT dataset and this derivative analysis as appropriate. MIT covers the authors' software code; third-party source data remain governed by upstream rights, including CC BY 4.0 attribution requirements.

## Stanford dataset

The associated research used the Stanford NMC calendar/cycle aging source dataset (https://doi.org/10.17605/OSF.IO/J2SN4), **not redistributed in this public GitHub repository**. Access the source through its original record and check its applicable terms independently.

## Scientific boundary

The bundled examples reproduce *paired evaluation metrics from precomputed predictions*. They do not enable full replication of raw-data reconstruction, feature creation, model training, hierarchical bootstrap/refits, or Stanford external predictions. Those tasks require separate workflows and original source datasets.

---

## 中文简要说明

本仓库的 KIT 示例预测由 Luh 与 Blank（2024）的公开电池老化数据集加工而来（DOI：10.35097/1969，原始来源许可 CC BY 4.0）。示例文件是作者对公开测量数据处理、训练模型后得到的**派生预测记录**，不是源作者直接提供的预测结果，也不是新增实验数据。使用时须保留源数据署名，并按原始许可履行再利用义务。

Stanford 原始数据及其完整外部验证流程不在这个轻量仓库中。MIT 许可证适用于本项目原创软件代码，不能覆盖第三方数据的许可。
