
# weighting-audit

**版本 0.1.2｜锂离子电池容量预测的评价单位敏感性审计工具**

[English](README.md) | [简体中文](README_中文.md)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24642344.svg)](https://doi.org/10.5281/zenodo.24642344)

## 1. 工具简介

`weighting-audit` 是一个开源 Python 科研工具，用于检验评价单位的选择如何影响电池容量预测模型的性能比较。

工具接收同一批测试记录上的两组配对预测结果：

- **基线预测：** 不使用已测量的容量历史。
- **历史预测：** 加入此前已测量的容量历史。

程序计算逐记录平均绝对误差（MAE）和电芯等权 MAE，报告加入容量历史后的配对误差变化，并识别两种评价单位下是否发生方向反转。

本工具不依赖具体预测算法，不负责重新训练或优化模型。

## 2. 仓库、版本与 DOI

| 项目 | 信息 |
|---|---|
| 软件名称 | weighting-audit |
| 当前正式版本 | v0.1.2 |
| GitHub 仓库 | [weighting-audit](https://github.com/suxvuw-regzu2-sivfIm/weighting-audit) |
| 正式发布版本 | [GitHub Release v0.1.2](https://github.com/suxvuw-regzu2-sivfIm/weighting-audit/releases/tag/v0.1.2) |
| Zenodo 版本 DOI | [10.5281/zenodo.24642344](https://doi.org/10.5281/zenodo.24642344) |
| Python 版本要求 | 3.10 或更高 |
| 软件许可证 | MIT |
| 自动化测试 | Python 3.10、3.11、3.12 |

上述 DOI 对应已经归档的 v0.1.2 软件版本。

历史版本 v0.1.1 保留在 [GitHub](https://github.com/suxvuw-regzu2-sivfIm/weighting-audit/releases/tag/v0.1.1) 和 [Zenodo](https://doi.org/10.5281/zenodo.24641678)。

v0.1.2 主要修复了公开仓库的测试文件依赖和说明文档问题，增加了持续集成测试。

## 3. 研究背景

电池老化数据通常包含多个物理电芯的重复测量记录。

由于实验计划、老化持续时间和数据可用性存在差异，不同电芯提供的有效测试记录数可能不相同。

因此，两种合理的误差聚合方法可能回答不同的科学问题。

**逐记录加权评价：** 每条测试记录权重相同。记录较多的电芯对最终误差贡献更大。

**电芯等权评价：** 先在每只电芯内部计算平均误差，再对电芯等权求平均。

如果不同电芯在加入容量历史后的误差变化不一致，两种评价方式可能给出相反的性能结论。

`weighting-audit` 用统一、可复查的计算程序量化这种评价敏感性。

两种评价单位没有天然唯一正确的选择，应根据评价总体及研究目的决定。

## 4. 主要功能

工具支持：

- 计算两组预测的逐记录 MAE。
- 计算两组预测的电芯等权 MAE。
- 计算加入容量历史后的配对误差增量。
- 自动检测评价单位方向反转。
- 输出逐电芯误差及有效记录数量。
- 验证权重差异的精确代数恒等式。
- 在 Ah、mAh 和 uAh 之间进行单位换算。
- 检查必需列和重复记录编号。
- 按指定规则处理缺失记录。
- 输出 JSON 和 CSV 结果。
- 使用 KIT 派生预测数据进行演示和测试。

工具不进行模型训练、时间验证、置信区间估计或因果推断。

## 5. 安装方法

### 环境要求

Python 3.10 或更高版本。

核心依赖为 NumPy 和 pandas。可选依赖用于绘图、测试和统计分析。

### 下载代码

打开 Mac 终端运行：

```bash
git clone https://github.com/suxvuw-regzu2-sivfIm/weighting-audit.git
cd weighting-audit
```

### 创建虚拟环境

适用于 macOS 或 Linux：

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 安装工具

仅安装核心功能：

```bash
python -m pip install -e .
```

安装测试、绘图和统计分析依赖：

```bash
python -m pip install -e ".[test,plot,statistics]"
```

### 验证安装

```bash
weighting-audit --version
weighting-audit --help
```

v0.1.2 的预期版本输出：

```text
weighting-audit 0.1.2
```

## 6. 复现主要评价示例

仓库中提供基于 KIT 公开电池老化数据生成的配对预测示例。

主示例共包含 3,744 条评价记录，涉及 228 只物理电芯。

### 随机森林

```bash
weighting-audit examples/kit_rf_primary_3744.csv --out audit_results/rf
```

预期 MAE（保留两位小数）：

| 评价指标 | 不加入历史 | 加入历史 |
|---|---:|---:|
| 逐记录 MAE（mAh） | 59.97 | 45.34 |
| 电芯等权 MAE（mAh） | 58.75 | 87.29 |

加入容量历史后，逐记录 MAE 降低，而电芯等权 MAE 升高。

预期诊断信息：

```text
SIGN REVERSAL
```

### Ridge 回归

```bash
weighting-audit examples/kit_ridge_primary_3744.csv --out audit_results/ridge
```

预期 MAE（保留两位小数）：

| 评价指标 | 不加入历史 | 加入历史 |
|---|---:|---:|
| 逐记录 MAE（mAh） | 130.64 | 53.46 |
| 电芯等权 MAE（mAh） | 132.65 | 93.74 |

对于这些 Ridge 预测结果，加入容量历史后，两种评价方式下的 MAE 均降低。

预期诊断信息：

```text
No sign reversal
```

这些结果只对应提供的评价记录，不能推断所有随机森林模型都会发生反转，也不能推断 Ridge 回归必然不会反转。

## 7. 输入格式与命令行参数

输入文件为 CSV，每行对应一条配对评价记录。

默认使用以下列名：

| 列名 | 含义 |
|---|---|
| `record_key` | 唯一记录编号 |
| `cell` | 物理电芯编号 |
| `q_Ah` | 实测容量 |
| `baseline_Ah` | 无历史预测容量 |
| `history_Ah` | 加入历史后的预测容量 |

两组预测必须对应相同的测试记录和预测目标。

### 自定义列名

```bash
weighting-audit predictions.csv \
  --cell battery_id \
  --truth measured_capacity \
  --baseline prediction_without_history \
  --history prediction_with_history \
  --record sample_id \
  --out audit_results/custom
```

### 容量单位

支持的输入单位：

- `Ah`：安时；
- `mAh`：毫安时；
- `uAh`：微安时。

程序统一使用 mAh 报告误差。

如果所有容量和预测值均使用 mAh：

```bash
weighting-audit predictions.csv \
  --truth-unit mAh \
  --baseline-unit mAh \
  --history-unit mAh \
  --out audit_results/mah
```

程序按照使用者声明的单位进行转换，不会自动判断原始单位标注是否正确。

### 缺失记录

默认情况下，必需字段缺失或包含非有限数值时，程序会报错。

如果允许同时删除两组预测中不完整的配对记录：

```bash
weighting-audit predictions.csv \
  --missing drop \
  --out audit_results/complete_pairs
```

程序会报告删除记录数量。

这种排除操作会改变评价总体，科研报告中应说明排除原因和最终样本量。

### 记录编号

程序默认检查记录编号是否重复。

确实没有可靠编号时，可以关闭该检查：

```bash
weighting-audit predictions.csv \
  --record none \
  --out audit_results/no_record_id
```

此操作会降低识别重复评价记录的能力。

## 8. 数学定义

设参与评价的物理电芯总数为 $N$。

对于电芯 $i$，设 $n_i$ 为有效测试记录数，$y_{ij}$ 为第 $j$ 条记录的真实容量，$\hat{y}_{ij}^{(m)}$ 为模型分支 $m$ 的预测容量。

### 8.1 单电芯平均绝对误差

$$
E_i^{(m)} =
\frac{1}{n_i}
\sum_{j=1}^{n_i}
\left|y_{ij}-\hat{y}_{ij}^{(m)}\right|
$$

### 8.2 逐记录加权 MAE

$$
L_{\mathrm{record}}^{(m)} =
\frac{\sum_{i=1}^{N}n_i E_i^{(m)}}
{\sum_{i=1}^{N}n_i}
$$

### 8.3 电芯等权 MAE

$$
L_{\mathrm{cell}}^{(m)} =
\frac{1}{N}
\sum_{i=1}^{N}E_i^{(m)}
$$

### 8.4 容量历史的配对误差增量

定义电芯 $i$ 加入容量历史后的误差变化：

$$
d_i =
E_i^{(\mathrm{history})}
-
E_i^{(\mathrm{baseline})}
$$

逐记录误差增量：

$$
\Delta_{\mathrm{record}} =
\frac{\sum_{i=1}^{N}n_i d_i}
{\sum_{i=1}^{N}n_i}
$$

电芯等权误差增量：

$$
\Delta_{\mathrm{cell}} =
\frac{1}{N}\sum_{i=1}^{N}d_i
$$

符号含义：

- 负值：加入容量历史后误差降低。
- 正值：加入容量历史后误差升高。
- 零值：相应评价方式下的总体 MAE 不变。

### 8.5 评价单位方向反转

当两种增量具有严格相反的非零符号时，定义为方向反转：

$$
\Delta_{\mathrm{record}}
\cdot
\Delta_{\mathrm{cell}} < 0
$$

程序使用较小的数值容差，以避免把浮点舍入误差判定为方向反转。

方向反转属于描述性结果，本身不是统计显著性检验。

### 8.6 精确加权恒等式

首先定义每只电芯的平均记录数：

$$
\bar{n} =
\frac{1}{N}\sum_{i=1}^{N}n_i
$$

定义每芯平均误差增量：

$$
\bar{d} =
\frac{1}{N}\sum_{i=1}^{N}d_i
$$

定义跨电芯的总体协方差项：

$$
C_{nd} =
\frac{1}{N}
\sum_{i=1}^{N}
(n_i-\bar{n})(d_i-\bar{d})
$$

两种评价方式的误差增量满足精确恒等式：

$$
\Delta_{\mathrm{record}}
-
\Delta_{\mathrm{cell}}
=
\frac{C_{nd}}{\bar{n}}
$$

这里的 $C_{nd}$ 采用以 $N$ 为分母的总体协方差定义，而不是以 $N-1$ 为分母的样本协方差。

该等式对给定评价记录严格成立。

它说明，两种加权方式下误差增量的差异，与每芯记录数和逐芯误差增量之间的关联有关。

但这种关联不能直接解释为记录数量对模型误差产生了因果影响。

两种评价方式均可服务于合理定义的科学评价目标。

## 9. 输出文件

每次成功运行后，会生成：

| 文件 | 内容 |
|---|---|
| `summary.json` | 总体 MAE、配对增量、样本数、方向反转及加权统计量 |
| `per_cell.csv` | 每芯记录数和两组模型的误差 |
| `record_counts.csv` | 每芯记录数量的频数分布 |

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

测试内容包括误差聚合、方向反转、数值恒等式、单位换算、缺失记录处理、重复编号及参考示例。

v0.1.2 发布时，GitHub Actions 已成功完成 Python 3.10、3.11 和 3.12 的测试任务。

软件测试通过不等于原始模型训练全过程得到独立验证，也不能证明结果可以直接推广到其他电池数据集。

## 11. 数据来源

### KIT 原始数据

示例预测记录来源于 KIT Luh–Blank 公开电池老化数据集。

原始数据 DOI：

https://doi.org/10.35097/1969

仓库中的示例 CSV 为研究过程中生成的派生预测记录，并非新采集的实验测量数据。

### Stanford 外部数据

关联研究还使用了独立收集的 Stanford 电池老化数据：

https://doi.org/10.17605/OSF.IO/J2SN4

当前公开软件仓库不包含 Stanford 原始实验测量文件或完整外部验证脚本。

Stanford 未来容量预测与 KIT 回顾性评价权重敏感性属于不同任务，不能将前者直接视为后者的跨实验室复现。

数据归属、许可及处理来源详见 [DATA_PROVENANCE.md](DATA_PROVENANCE.md)。

## 12. 可复现性范围

当前公开仓库支持：

1. 安装和运行 Python 审计工具。
2. 运行自动化软件测试。
3. 利用 KIT 派生预测示例复算部分主要 MAE 指标。
4. 检查逐电芯误差和记录数量分布。
5. 验证两种评价方式之间的精确加权恒等式。

当前仓库尚未公开以下完整流程：

- 从 KIT 原始测量文件重建分析数据。
- 原始预测模型训练及超参数选择。
- 完整层级重采样及模型重新拟合。
- Stanford 原始数据处理和外部预测。
- 全部论文主图及补充材料的生成流程。

因此，当前工具仓库不能被描述为关联论文从原始数据到全部结果的一键复现项目。

## 13. 使用限制

- 结果依赖输入预测数据及评价样本。
- 检测到方向反转不等于统计显著。
- 软件不独立检查模型训练数据泄漏。
- 记录数量与误差的关联不能直接解释为因果关系。
- 软件不证明结论能够普遍推广到其他电池化学体系或实验室。
- 软件不提供电池安全告警或实际运维决策。

涉及统计推断时，应进一步考虑同一物理电芯内的重复测量，以及相同实验工况下电芯之间的依赖关系。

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

## 15. 许可与作者

研究者自行编写的软件源代码采用 MIT License 开源，详见 [LICENSE](LICENSE)。

第三方实验数据仍应遵守原始数据来源的许可及署名要求。

**作者：** Jialong Zhou、Long Lin

## 16. 正式软件引用

使用本版本软件的研究，可引用：

Zhou, J., and Lin, L. (2026). *weighting-audit: Evaluation-unit sensitivity auditing for battery capacity prediction* (Version 0.1.2) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.24642344

对应 GitHub 固定版本：

https://github.com/suxvuw-regzu2-sivfIm/weighting-audit/releases/tag/v0.1.2

建议涉及结果复现的论文优先引用 v0.1.2 的版本专属 DOI。
