
# weighting-audit

**版本 0.1.2｜锂离子电池容量预测的评价单位敏感性审计工具**

[English](README.md) | [简体中文](README_中文.md)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24642344.svg)](https://doi.org/10.5281/zenodo.24642344)

## 1. 工具简介

`weighting-audit` 是一个开源 Python 科研工具，用于分析评价单位的选择如何影响电池容量预测模型的性能比较。

工具接收同一批独立测试记录上的两组配对预测结果：

- **基线预测：** 不使用此前测量的容量历史。
- **历史预测：** 加入此前已测量的容量历史。

程序分别计算逐记录平均绝对误差和电芯等权平均绝对误差（MAE），报告加入容量历史后的误差变化，并识别两种评价单位下的变化方向是否相反。

工具不依赖特定预测算法，不负责重新训练或优化预测模型。

## 2. 仓库、版本与软件引用

| 项目 | 信息 |
|---|---|
| 软件名称 | weighting-audit |
| 当前正式版本 | v0.1.2 |
| GitHub | [开源仓库](https://github.com/suxvuw-regzu2-sivfIm/weighting-audit) |
| GitHub Release | [v0.1.2](https://github.com/suxvuw-regzu2-sivfIm/weighting-audit/releases/tag/v0.1.2) |
| Zenodo DOI | [10.5281/zenodo.24642344](https://doi.org/10.5281/zenodo.24642344) |
| 编程语言 | Python |
| Python 要求 | 3.10或更高 |
| 软件许可证 | MIT |
| 自动化测试 | Python 3.10、3.11、3.12 |

v0.1.2 修复了公开仓库测试依赖、核心程序文件和说明文档中的问题，并增加了多版本 Python 自动化测试。

历史版本可通过 [GitHub v0.1.1](https://github.com/suxvuw-regzu2-sivfIm/weighting-audit/releases/tag/v0.1.1) 和 [Zenodo 归档](https://doi.org/10.5281/zenodo.24641678) 查询。

当前正式版本对应的 DOI 为 10.5281/zenodo.24642344。

## 3. 研究背景

电池老化数据通常包含多只物理电芯的重复测量。

由于实验计划、老化过程持续时间及数据可用性不同，每只电芯可能提供不同数量的有效评价记录。

因此，两种常见的误差聚合方法对应不同的评价问题。

**逐记录加权评价：**

每条评价记录具有相同权重。记录较多的电芯对总体误差影响更大。

**电芯等权评价：**

先计算每只电芯内部的平均预测误差，再对所有参与评价的物理电芯等权平均。

当不同电芯加入容量历史后的误差变化不一致时，两种评价方式可能得到方向相反的性能结论。

`weighting-audit` 通过统一计算程序识别和量化这种评价敏感性。

两种评价方式没有天然唯一正确的选择，应根据评价总体和科学研究目标进行判断。

## 4. 主要功能

工具支持：

- 计算两组预测的逐记录 MAE。
- 计算两组预测的电芯等权 MAE。
- 计算加入容量历史后的配对误差增量。
- 自动检测评价单位方向反转。
- 输出每只电芯的误差与有效记录数量。
- 检查两种加权方式之间的精确代数恒等式。
- 在 Ah、mAh 和 uAh 之间转换容量单位。
- 验证必需数据列。
- 检查重复记录编号。
- 按指定规则处理缺失数据。
- 输出 JSON 和 CSV 文件。
- 使用 KIT 派生预测数据运行示例和自动化测试。

本工具用于已有预测结果的事后审计，不进行模型训练、超参数选择、时间验证、统计置信区间估计或因果推断。

## 5. 安装方法

### 环境要求

Python 3.10 或更高版本。

核心依赖为 NumPy 和 pandas。其他可选依赖用于绘图、统计分析和测试。

### 下载代码

在 Mac 终端运行：

```bash
git clone https://github.com/suxvuw-regzu2-sivfIm/weighting-audit.git
cd weighting-audit
```

### 创建独立 Python 环境

macOS 或 Linux：

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 安装工具

仅安装核心工具：

```bash
python -m pip install -e .
```

安装可选依赖：

```bash
python -m pip install -e ".[test,plot,statistics]"
```

### 验证安装

```bash
weighting-audit --version
weighting-audit --help
```

v0.1.2 的预期输出为：

```text
weighting-audit 0.1.2
```

## 6. 复现主要评价示例

公开仓库包含基于 KIT 电池老化数据生成的配对预测示例。

每份主示例包含 3,744 条评价记录，涉及 228 只物理电芯。

### 6.1 随机森林示例

运行：

```bash
weighting-audit examples/kit_rf_primary_3744.csv --out audit_results/rf
```

预期结果（MAE，单位 mAh，保留两位小数）：

| 评价指标 | 不加入历史 | 加入历史 |
|---|---:|---:|
| 逐记录 MAE | 59.97 | 45.34 |
| 电芯等权 MAE | 58.75 | 87.29 |

加入容量历史后，逐记录 MAE 降低，而电芯等权 MAE 升高。

因此，程序应输出：

```text
SIGN REVERSAL
```

表示存在评价单位方向反转。

### 6.2 Ridge 回归示例

运行：

```bash
weighting-audit examples/kit_ridge_primary_3744.csv --out audit_results/ridge
```

预期结果（MAE，单位 mAh，保留两位小数）：

| 评价指标 | 不加入历史 | 加入历史 |
|---|---:|---:|
| 逐记录 MAE | 130.64 | 53.46 |
| 电芯等权 MAE | 132.65 | 93.74 |

加入容量历史后，两种评价单位下的 MAE 均降低。

因此，程序应输出：

```text
No sign reversal
```

这些结果仅对应公开提供的配对预测记录。

不能据此认为所有随机森林模型都会发生方向反转，也不能认为 Ridge 回归不会发生方向反转。

## 7. 输入格式与命令行参数

输入文件为 CSV 格式，每行对应一条配对评价记录。

默认列名如下：

| 列名 | 含义 |
|---|---|
| `record_key` | 唯一评价记录编号 |
| `cell` | 物理电芯编号 |
| `q_Ah` | 实测容量 |
| `baseline_Ah` | 不加入容量历史的预测容量 |
| `history_Ah` | 加入容量历史的预测容量 |

两组预测必须对应相同的测试记录与预测目标。

### 7.1 自定义列名

如果输入文件使用其他列名，可以执行：

```bash
weighting-audit predictions.csv --cell battery_id --truth measured_capacity --baseline prediction_without_history --history prediction_with_history --record sample_id --out audit_results/custom
```

### 7.2 容量单位

支持以下输入单位：

- `Ah`：安时。
- `mAh`：毫安时。
- `uAh`：微安时。

程序统一使用 mAh 报告 MAE 和误差增量。

如果输入数据均以 mAh 为单位：

```bash
weighting-audit predictions.csv --truth-unit mAh --baseline-unit mAh --history-unit mAh --out audit_results/mah
```

程序根据使用者声明的单位进行换算，不能单纯依靠数值判断原始单位是否标记正确。

### 7.3 缺失数据处理

默认情况下，必需字段包含缺失值或非有限数值时，程序会报错。

允许删除不完整的配对记录时：

```bash
weighting-audit predictions.csv --missing drop --out audit_results/complete_pairs
```

删除操作同时作用于两组预测，以确保使用相同的有效评价样本。

程序会报告被排除的记录数量。

由于排除记录可能改变评价总体，科研报告中应说明排除依据及最终样本规模。

### 7.4 记录编号

程序默认检查记录编号是否重复。

如果确实没有可靠的记录编号，可以关闭该检查：

```bash
weighting-audit predictions.csv --record none --out audit_results/no_record_id
```

关闭此功能会降低识别重复评价记录的能力，使用时应谨慎。

## 8. 数学定义

为了避免 GitHub Markdown 数学公式渲染问题，本节统一使用纯文本数学记号。

所有表达式均可直接阅读，不需要额外的 LaTeX 渲染环境。

### 8.1 符号定义

- `N`：参与评价的物理电芯总数。
- `i`：物理电芯编号，取值范围为1至N。
- `n_i`：第i只电芯的有效评价记录数量。
- `j`：第i只电芯内部的记录编号。
- `y_ij`：第i只电芯第j条记录的实测容量。
- `pred_ij(m)`：模型分支m的预测容量。
- `E_i(m)`：模型分支m在电芯i上的平均绝对误差。
- `SUM`：对指定范围内的数值求和。
- `ABS`：取绝对值。

模型分支m可以为 `baseline` 或 `history`。

### 8.2 单电芯平均绝对误差

对电芯i的所有评价记录计算平均绝对误差：

`E_i(m) = SUM(j=1..n_i, ABS(y_ij - pred_ij(m))) / n_i`

该表达式表示先计算各记录的预测绝对误差，再除以该电芯的有效记录数。

### 8.3 逐记录加权 MAE

逐记录评价中，每条测试记录权重相同：

`L_record(m) = SUM(i=1..N, n_i * E_i(m)) / SUM(i=1..N, n_i)`

记录数量较多的电芯，对总体误差贡献较大。

### 8.4 电芯等权 MAE

先计算每只电芯的 MAE，再对所有电芯等权平均：

`L_cell(m) = SUM(i=1..N, E_i(m)) / N`

每只参与评价的电芯具有相同权重。

### 8.5 加入容量历史后的误差增量

定义电芯i加入容量历史后的误差变化：

`d_i = E_i(history) - E_i(baseline)`

逐记录加权误差增量为：

`Delta_record = SUM(i=1..N, n_i * d_i) / SUM(i=1..N, n_i)`

电芯等权误差增量为：

`Delta_cell = SUM(i=1..N, d_i) / N`

按照上述符号约定：

- 误差增量为负，表示加入容量历史后 MAE 降低。
- 误差增量为正，表示加入容量历史后 MAE 升高。
- 误差增量为零，表示对应评价方式下总体 MAE 没有变化。

### 8.6 评价单位方向反转

当两种误差增量具有严格相反的非零符号时，定义为方向反转：

`Delta_record * Delta_cell < 0`

程序采用较小的数值容差，避免将浮点舍入误差误判为有实际意义的方向反转。

方向反转是针对给定预测记录的描述性结果，不能直接解释为统计显著性。

### 8.7 精确加权恒等式

首先定义每只电芯的平均评价记录数量：

`n_bar = SUM(i=1..N, n_i) / N`

定义所有电芯的平均误差增量：

`d_bar = SUM(i=1..N, d_i) / N`

定义跨电芯的总体协方差项：

`C_nd = SUM(i=1..N, (n_i - n_bar) * (d_i - d_bar)) / N`

两种评价方式下的误差增量满足以下精确恒等式：

`Delta_record - Delta_cell = C_nd / n_bar`

这里的协方差采用以N为分母的总体协方差定义，而不是以N-1为分母的样本协方差定义。

该等式对给定评价记录严格成立。

它说明，两种误差聚合方式之间的差异取决于每芯记录数量与逐芯误差增量之间的关联。

但是，该恒等式本身不能证明记录数量导致预测误差发生变化。

### 8.8 科学解释

逐记录评价与电芯等权评价对应不同的评价目标。

逐记录 MAE 描述所有评价记录上的平均误差。

电芯等权 MAE 描述各物理电芯内部平均误差的跨电芯平均值。

工具同时报告两种结果，不自动判断哪一种评价方式具有普遍优越性。

如果需要统计推断，应另行采用符合数据层级结构的不确定性分析方法。

## 9. 输出文件

每次成功执行后，程序在 `--out` 指定的目录中生成三个文件。

| 文件名 | 内容 |
|---|---|
| `summary.json` | 总体MAE、误差增量、记录数量、方向反转及权重统计 |
| `per_cell.csv` | 每芯有效记录数及两组预测误差 |
| `record_counts.csv` | 每芯评价记录数量分布 |

输出目录示例：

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

这些文件可以用于逐电芯误差检查、记录数量分析和独立结果核对。

## 10. 自动化测试

在仓库根目录执行：

```bash
python -m unittest discover -s tests -v
```

测试内容包括：

- 误差聚合计算。
- 已知方向反转案例。
- 无方向反转案例。
- 数值恒等式。
- 容量单位换算。
- 缺失数据处理。
- 重复记录编号检查。
- 输入参数验证。
- KIT 参考预测示例。

v0.1.2 发布时，GitHub Actions 已在 Python 3.10、3.11 和 3.12 环境中成功完成自动测试。

软件测试通过并不等于原始预测模型的全部训练过程已经得到独立验证，也不能证明结果可以推广到其他电池数据集。

## 11. 数据来源与处理说明

### 11.1 KIT 数据集

公开示例预测来源于 KIT Luh-Blank 电池老化数据集。

原始数据 DOI：

https://doi.org/10.35097/1969

仓库中的 CSV 文件是基于公开实验测量生成的派生预测记录，不是新采集的实验数据。

使用这些数据时应遵守原始数据来源的许可和署名要求。

### 11.2 Stanford 数据集

关联研究还使用独立收集的 Stanford 电池老化数据。

原始数据来源：

https://doi.org/10.17605/OSF.IO/J2SN4

当前公开工具仓库不包含 Stanford 原始实验测量文件，也不包含完整的 Stanford 外部验证脚本。

Stanford 未来容量预测与 KIT 回顾性评价权重反转属于不同的研究任务。

不能直接将 Stanford 的未来预测结果视为对 KIT 权重反转现象的跨实验室独立复现。

详细的数据来源和授权信息参见 [DATA_PROVENANCE.md](DATA_PROVENANCE.md)。

## 12. 可复现性范围

当前 GitHub 仓库能够支持：

1. 安装和运行 Python 评价审计工具。
2. 执行自动化测试。
3. 使用 KIT 派生预测记录复算部分主要 MAE 指标。
4. 检查每芯误差和记录数量分布。
5. 验证精确加权恒等式。

当前公开仓库尚未提供以下完整流程：

- KIT 原始实验测量重建。
- 原始模型训练与超参数选择。
- 全部层级重采样及模型重新拟合。
- Stanford 原始数据处理与外部预测。
- 全部论文图表和补充材料的生成。

因此，当前仓库是通用评价审计工具，不应描述为关联论文从原始数据到全部结果的一键复现项目。

## 13. 使用限制

本工具具有以下限制：

- 结果依赖使用者提供的预测记录和评价样本。
- 检测到方向反转不等于通过统计显著性检验。
- 程序不独立检查模型训练是否存在数据泄漏。
- 每芯记录数量与误差变化之间的关联不能直接解释为因果关系。
- 程序不能保证结果适用于所有电池化学体系或实验室。
- 程序不提供实际电池安全告警或运行维护决策。

需要开展统计推断时，应进一步考虑同一物理电芯内部的重复测量，以及相同实验条件下不同电芯之间可能存在的依赖关系。

## 14. 仓库目录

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

目录说明：

- `weighting_audit/`：Python核心计算模块。
- `tests/`：自动化测试。
- `examples/`：KIT派生预测示例。
- `.github/workflows/`：GitHub自动测试配置。
- `DATA_PROVENANCE.md`：数据来源及许可说明。
- `CITATION.cff`：软件引用元数据。
- `pyproject.toml`：软件安装配置和依赖。
- `LICENSE`：软件许可证。

## 15. 软件许可与作者

本项目原创软件代码使用 [MIT License](LICENSE) 开源。

第三方实验数据仍受原始许可、署名和再分发要求约束。

**作者：** Jialong Zhou、Long Lin

## 16. 正式软件引用

使用本版本软件的研究，可以引用：

Zhou, J., and Lin, L. (2026). *weighting-audit: Evaluation-unit sensitivity auditing for battery capacity prediction* (Version 0.1.2) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.24642344

对应的 GitHub 固定版本：

https://github.com/suxvuw-regzu2-sivfIm/weighting-audit/releases/tag/v0.1.2

对于需要复现本版本计算结果的研究，建议优先引用该版本专属 DOI。
