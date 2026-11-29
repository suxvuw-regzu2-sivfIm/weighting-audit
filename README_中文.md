
# weighting-audit

**版本 0.1.2｜锂离子电池容量预测的评价单位敏感性审计工具**

[English](README.md) | [简体中文](README_中文.md)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24642344.svg)](https://doi.org/10.5281/zenodo.24642344)

## 1. 工具简介

`weighting-audit` 是一个开源 Python 科研工具，用于分析评价单位的选择如何影响电池容量预测模型的性能比较。

工具接收同一批评价记录上的两组配对预测结果：

- **基线预测：** 不使用此前测量的容量历史。
- **历史预测：** 加入此前已测量的容量历史。

程序分别计算逐记录平均绝对误差和电芯等权平均绝对误差（MAE），报告加入容量历史后的误差变化，并识别两种评价单位下是否发生方向反转。

工具不依赖特定预测算法，不负责重新训练或优化预测模型。

## 2. 仓库、版本与 DOI

| 项目 | 信息 |
|---|---|
| 软件名称 | weighting-audit |
| 当前正式版本 | v0.1.2 |
| GitHub 仓库 | [weighting-audit](https://github.com/suxvuw-regzu2-sivfIm/weighting-audit) |
| GitHub Release | [v0.1.2](https://github.com/suxvuw-regzu2-sivfIm/weighting-audit/releases/tag/v0.1.2) |
| Zenodo 版本 DOI | [10.5281/zenodo.24642344](https://doi.org/10.5281/zenodo.24642344) |
| Python 版本要求 | 3.10 或更高 |
| 软件许可证 | MIT |
| 自动化测试 | Python 3.10、3.11、3.12 |

上述 DOI 对应已经归档的 v0.1.2 软件版本。

历史版本 v0.1.1 保留在 [GitHub](https://github.com/suxvuw-regzu2-sivfIm/weighting-audit/releases/tag/v0.1.1) 和 [Zenodo](https://doi.org/10.5281/zenodo.24641678)。

v0.1.2 主要修复了公开仓库中的测试文件依赖和说明文档问题，增加了持续集成自动化测试。

## 3. 研究背景

电池老化数据通常包含多只物理电芯的重复测量记录。

由于实验计划、老化持续时间和数据可用性存在差异，每只电芯可能提供不同数量的有效评价记录。

因此，两种常见的误差聚合方法可能回答不同的科学问题。

**逐记录加权评价：** 每条评价记录具有相同权重，记录较多的电芯对总体误差影响更大。

**电芯等权评价：** 先计算每只电芯内部的平均预测误差，再对所有参与评价的物理电芯等权平均。

如果不同电芯在加入容量历史后的误差变化不一致，两种评价方式可能得到方向相反的结论。

`weighting-audit` 将这种评价敏感性转化为可以计算、检查和复现的结果。

两种评价方式均可用于合理定义的科学问题，并不存在天然唯一正确的选择。

## 4. 主要功能

本工具支持：

- 计算两组预测的逐记录 MAE。
- 计算两组预测的电芯等权 MAE。
- 计算加入容量历史后的配对误差增量。
- 自动检测评价单位方向反转。
- 输出逐电芯误差和有效记录数。
- 验证两种评价单位之间的精确加权恒等式。
- 在 Ah、mAh、uAh 之间转换容量单位。
- 检查必需的数据列与重复记录编号。
- 按指定规则处理缺失记录。
- 输出 JSON 和 CSV 结果文件。
- 使用 KIT 派生预测记录进行演示和自动化测试。

工具用于已有预测结果的事后评价，不进行模型训练、参数选择、统计置信区间估计或因果推断。

## 5. 安装方法

### 5.1 环境要求

Python 3.10 或更高版本。

核心依赖为 NumPy 和 pandas。可选依赖用于测试、绘图与统计分析。

### 5.2 下载代码

在 Mac 终端执行：

```bash
git clone https://github.com/suxvuw-regzu2-sivfIm/weighting-audit.git
cd weighting-audit
```

### 5.3 创建独立 Python 环境

适用于 macOS 和 Linux：

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 5.4 安装工具

安装核心功能：

```bash
python -m pip install -e .
```

安装可选依赖：

```bash
python -m pip install -e ".[test,plot,statistics]"
```

### 5.5 验证安装

```bash
weighting-audit --version
weighting-audit --help
```

v0.1.2 的预期版本输出：

```text
weighting-audit 0.1.2
```

## 6. 复现主要评价示例

公开仓库包含基于 KIT 电池老化数据生成的配对预测示例。

主示例包含 3,744 条评价记录，涉及 228 只物理电芯。

### 6.1 随机森林

运行：

```bash
weighting-audit examples/kit_rf_primary_3744.csv --out audit_results/rf
```

预期 MAE（单位：mAh，保留两位小数）：

| 评价指标 | 不加入容量历史 | 加入容量历史 |
|---|---:|---:|
| 逐记录 MAE | 59.97 | 45.34 |
| 电芯等权 MAE | 58.75 | 87.29 |

加入容量历史后，逐记录 MAE 降低，而电芯等权 MAE 升高。

程序应报告：

```text
SIGN REVERSAL
```

表示出现评价单位方向反转。

### 6.2 Ridge 回归

运行：

```bash
weighting-audit examples/kit_ridge_primary_3744.csv --out audit_results/ridge
```

预期 MAE（单位：mAh，保留两位小数）：

| 评价指标 | 不加入容量历史 | 加入容量历史 |
|---|---:|---:|
| 逐记录 MAE | 130.64 | 53.46 |
| 电芯等权 MAE | 132.65 | 93.74 |

在这组 Ridge 预测结果中，加入容量历史后，两种评价单位下的 MAE 均降低。

程序应报告：

```text
No sign reversal
```

这些结果只对应公开的评价记录，不能据此推断所有随机森林都会出现反转，也不能推断 Ridge 回归不会发生反转。

## 7. 输入格式与命令行参数

输入数据为 CSV 文件，每行对应一条配对评价记录。

默认列名如下：

| 列名 | 含义 |
|---|---|
| `record_key` | 唯一评价记录编号 |
| `cell` | 物理电芯编号 |
| `q_Ah` | 实测容量 |
| `baseline_Ah` | 不加入容量历史的预测值 |
| `history_Ah` | 加入容量历史的预测值 |

两组预测必须对应相同的测试记录和预测目标。

### 7.1 自定义列名

```bash
weighting-audit predictions.csv \
  --cell battery_id \
  --truth measured_capacity \
  --baseline prediction_without_history \
  --history prediction_with_history \
  --record sample_id \
  --out audit_results/custom
```

### 7.2 容量单位

支持以下输入单位：

- `Ah`：安时。
- `mAh`：毫安时。
- `uAh`：微安时。

程序统一以 mAh 报告预测误差。

如果输入数据均使用 mAh：

```bash
weighting-audit predictions.csv \
  --truth-unit mAh \
  --baseline-unit mAh \
  --history-unit mAh \
  --out audit_results/mah
```

程序根据使用者声明的单位进行换算，不能仅凭数值识别原始单位标注是否正确。

### 7.3 缺失数据

默认情况下，必需字段包含缺失或非有限数值时，程序会报错。

允许删除不完整的配对记录时：

```bash
weighting-audit predictions.csv \
  --missing drop \
  --out audit_results/complete_pairs
```

删除操作会同时作用于两组预测，以保证使用相同的评价样本。

由于排除记录会改变评价总体，科研报告应说明排除依据和最终样本数。

### 7.4 记录编号

工具默认检查记录编号是否重复。

如果确实没有可靠编号，可以关闭检查：

```bash
weighting-audit predictions.csv \
  --record none \
  --out audit_results/no_record_id
```

此操作会降低识别重复评价记录的能力，应谨慎使用。

## 8. 数学定义

设参与评价的物理电芯总数为 $N$。

对于电芯 $i$，设 $n_i$ 为有效评价记录数，$y_{ij}$ 为第 $j$ 条记录的实测容量，$\hat{y}_{ij}^{(m)}$ 为模型分支 $m$ 对应的预测容量。

模型分支可为不加入容量历史的基线模型，或加入容量历史的历史模型。

### 8.1 单电芯平均绝对误差

电芯 $i$ 在模型分支 $m$ 下的 MAE 为：

```math
E_i^{(m)} = \frac{1}{n_i}\sum_{j=1}^{n_i}\left|y_{ij}-\hat{y}_{ij}^{(m)}\right|
```

### 8.2 逐记录加权 MAE

逐记录评价中，每条记录具有相同权重：

```math
L_{\mathrm{record}}^{(m)} = \frac{\sum_{i=1}^{N}n_i E_i^{(m)}}{\sum_{i=1}^{N}n_i}
```

记录数较多的电芯对总体误差贡献更大。

### 8.3 电芯等权 MAE

先计算每只电芯的误差，再对所有物理电芯等权平均：

```math
L_{\mathrm{cell}}^{(m)} = \frac{1}{N}\sum_{i=1}^{N}E_i^{(m)}
```

每只参与评价的物理电芯具有相同权重。

### 8.4 加入容量历史后的配对误差增量

定义电芯 $i$ 加入容量历史后的 MAE 变化：

```math
d_i = E_i^{(\mathrm{history})} - E_i^{(\mathrm{baseline})}
```

逐记录加权误差增量为：

```math
\Delta_{\mathrm{record}} = \frac{\sum_{i=1}^{N}n_i d_i}{\sum_{i=1}^{N}n_i}
```

电芯等权误差增量为：

```math
\Delta_{\mathrm{cell}} = \frac{1}{N}\sum_{i=1}^{N}d_i
```

按照以上符号约定：

- 增量为负，表示加入容量历史后 MAE 降低。
- 增量为正，表示加入容量历史后 MAE 升高。
- 增量为零，表示对应评价单位下总体 MAE 不变。

### 8.5 评价单位方向反转

当两种误差增量具有严格相反的非零符号时，定义为方向反转：

```math
\Delta_{\mathrm{record}}\cdot\Delta_{\mathrm{cell}} < 0
```

程序使用较小的数值容差，避免将浮点舍入误差误判为方向反转。

方向反转是针对给定评价记录的描述性结论，本身不是统计显著性检验。

### 8.6 精确加权恒等式

定义每只电芯的平均评价记录数：

```math
\bar{n} = \frac{1}{N}\sum_{i=1}^{N}n_i
```

定义跨电芯的平均误差增量：

```math
\bar{d} = \frac{1}{N}\sum_{i=1}^{N}d_i
```

定义以物理电芯为单位的总体协方差项：

```math
C_{nd} = \frac{1}{N}\sum_{i=1}^{N}(n_i-\bar{n})(d_i-\bar{d})
```

两种误差增量满足如下精确恒等式：

```math
\Delta_{\mathrm{record}}-\Delta_{\mathrm{cell}} = \frac{C_{nd}}{\bar{n}}
```

其中协方差项以 $N$ 为分母，而不是以 $N-1$ 为分母。

该恒等式对给定评价记录严格成立。

它说明，两种评价方式下的误差增量差异，与每芯记录数及逐芯误差增量之间的关联有关。

但这种关联不能直接解释为记录数量对模型误差的因果影响。

### 8.7 科学解释

逐记录评价与电芯等权评价回答不同的科学问题。

本工具同时报告两者，不自动认定某一种评价方式更正确，也不自动选择更优模型。

如需形成总体统计推断，应采用符合电芯重复测量和实验工况层级结构的不确定性分析。

## 9. 输出文件

每次成功运行后，程序在指定目录中生成：

| 文件名 | 内容 |
|---|---|
| `summary.json` | 总体 MAE、误差增量、样本数、反转标记和权重统计 |
| `per_cell.csv` | 每芯记录数及配对预测误差 |
| `record_counts.csv` | 每芯有效评价记录数的频数分布 |

输出目录示例：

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

## 10. 自动化测试

在仓库根目录运行：

```bash
python -m unittest discover -s tests -v
```

测试内容包括误差聚合、方向反转、数值恒等式、单位换算、缺失数据处理、重复编号和 KIT 参考示例。

v0.1.2 发布时，GitHub Actions 已成功完成 Python 3.10、3.11 和 3.12 的自动测试任务。

软件测试通过不等于原始模型训练过程已经得到独立验证，也不能证明结果可以直接推广到其他电池数据。

## 11. 数据来源与处理说明

### 11.1 KIT 数据集

公开示例预测来源于 KIT Luh–Blank 电池老化数据集。

原始数据 DOI：

https://doi.org/10.35097/1969

仓库中的预测 CSV 是派生研究记录，不是新采集的实验测量。

### 11.2 Stanford 数据集

关联研究还使用了独立收集的 Stanford 电池老化数据。

原始数据来源：

https://doi.org/10.17605/OSF.IO/J2SN4

当前公开工具仓库不包含 Stanford 原始测量文件或完整外部验证程序。

Stanford 未来容量预测与 KIT 回顾性评价权重敏感性属于不同的评价任务，不能将前者直接解释为后者的独立重复验证。

详细的数据来源、授权与处理信息参见 [DATA_PROVENANCE.md](DATA_PROVENANCE.md)。

## 12. 可复现性范围

目前公开的 GitHub 仓库支持：

1. 安装及运行 Python 评价审计工具。
2. 执行自动化软件测试。
3. 使用 KIT 派生预测记录复算部分主要 MAE 指标。
4. 检查逐电芯误差和记录数量分布。
5. 验证精确加权恒等式。

当前仓库尚未公开以下完整流程：

- KIT 原始实验测量数据重建。
- 原始预测模型训练与参数选择。
- 全部层级重采样和模型重新拟合。
- Stanford 原始数据处理与外部预测。
- 全部论文主图及补充材料的生成。

因此，当前仓库属于可复用的评价审计工具，不应描述为整篇论文从原始数据到全部结果的一键复现项目。

## 13. 使用限制

- 结果依赖输入预测记录和评价样本。
- 检测到方向反转不等于具有统计显著性。
- 软件不独立检查模型训练是否存在数据泄漏。
- 记录数量与误差变化之间的关联不能直接作为因果证据。
- 软件不证明结论能够普遍推广到其他电池化学体系或实验室。
- 软件不提供实际电池安全告警或运行维护决策。

若需要统计推断，应考虑同一电芯内部的重复测量，以及实验工况相同时不同电芯之间可能存在的依赖关系。

## 14. 仓库结构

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

## 15. 软件许可与作者

本项目原创软件代码采用 [MIT License](LICENSE) 开源。

第三方原始实验数据仍须遵守相应的许可、署名及再分发要求。

**作者：** Jialong Zhou、Long Lin

## 16. 正式软件引用

使用本版本软件的研究，可引用：

Zhou, J., and Lin, L. (2026). *weighting-audit: Evaluation-unit sensitivity auditing for battery capacity prediction* (Version 0.1.2) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.24642344

对应的 GitHub 固定版本：

https://github.com/suxvuw-regzu2-sivfIm/weighting-audit/releases/tag/v0.1.2

涉及本版本评价结果复现的研究，建议优先引用其版本专属 DOI。
