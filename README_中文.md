# weighting-audit

**版本 0.1.2（待发布补丁版）｜电池容量预测评价单位敏感性审计**

[English](README.md) | [简体中文](README_中文.md)

`weighting-audit` 是一个开源 Python 工具，用于对**同一批独立测试记录**上的两组预测进行事后评价：一组不使用已测量容量历史，另一组使用容量历史。工具计算逐记录 MAE 和电芯等权 MAE，并判断两种口径下的误差变化是否发生方向反转。

**公开范围：** 当前仓库只包含审计工具、自动化测试及部分 KIT 派生预测示例，**不包含**从 KIT 原始数据重建、模型训练、完整层级重采样、Stanford 外部验证及全部论文制图的完整流程。

## 仓库、版本与 DOI

- GitHub：https://github.com/suxvuw-regzu2-sivfIm/weighting-audit
- 软件源码许可：[MIT](LICENSE)；示例预测记录须另外遵守来源数据的许可，详见 [数据来源说明](DATA_PROVENANCE.md)。
- 本次待发布补丁：**v0.1.2**（修复公开仓库测试引用缺失文件的问题，并统一说明文档）。
- 已归档历史版本：[v0.1.1 GitHub Release](https://github.com/suxvuw-regzu2-sivfIm/weighting-audit/releases/tag/v0.1.1)。
- v0.1.1 版本 DOI：[10.5281/zenodo.24641678](https://doi.org/10.5281/zenodo.24641678)。
- **v0.1.2 DOI：尚未生成。不能用 v0.1.1 的 DOI 冒充新版 DOI。**

作者：**Jialong Zhou（周佳龙）、Long Lin（林珑）**。通讯作者：**Long Lin**，邮箱 `linlongprofessor@outlook.com`。

## 为什么需要两种评价单位？

电池老化数据通常含有多只物理电芯的重复测量，且各电芯观测记录数不同。逐记录评价使记录较多的电芯影响更大；电芯等权评价先在每芯内取平均，再对全部电芯等权平均。两种方法对应不同的评价目标，并不天然存在唯一正确的选择。

本工具同时报告两种结果。**方向反转只是描述性发现，并不自动表示统计显著、数据泄漏或因果关系。**

## 安装

要求 **Python 3.10 或更新版本**。

```bash
git clone https://github.com/suxvuw-regzu2-sivfIm/weighting-audit.git
cd weighting-audit
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[test]"
weighting-audit --version
```

本次补丁完成后，应输出 `weighting-audit 0.1.2`。

## 运行公开示例

在仓库根目录执行：

```bash
weighting-audit examples/kit_rf_primary_3744.csv --out audit_results/rf
weighting-audit examples/kit_ridge_primary_3744.csv --out audit_results/ridge
```

两份示例均为 **228 只电芯、3,744 条配对测试记录**，预期 MAE（mAh，保留两位小数）：

| 模型 | 评价单位 | 不加入历史 | 加入历史 |
|---|---|---:|---:|
| 随机森林 | 逐记录 | 59.97 | 45.34 |
| 随机森林 | 电芯等权 | 58.75 | 87.29 |
| Ridge | 逐记录 | 130.64 | 53.46 |
| Ridge | 电芯等权 | 132.65 | 93.74 |

随机森林示例应输出 `SIGN REVERSAL`，Ridge 示例应输出 `No sign reversal`。这不意味着所有随机森林必然反转，或 Ridge 必然不会反转。

## 输入格式

CSV 每行对应一条配对测试记录，默认列名：

| 字段 | 含义 |
|---|---|
| `record_key` | 测试记录唯一编号 |
| `cell` | 物理电芯编号 |
| `q_Ah` | 实测容量 |
| `baseline_Ah` | 不使用容量历史的预测 |
| `history_Ah` | 使用容量历史的预测 |

默认输入单位为 Ah，输出 MAE 统一为 mAh。可以通过 `--truth-unit`、`--baseline-unit`、`--history-unit` 分别指定 `Ah`、`mAh` 或 `uAh`；使用 `weighting-audit --help` 查看自定义列名参数。

程序默认遇到缺失或非有限值报错；`--missing drop` 会同时从两种模型的比较中删除不完整记录，并报告删除数量。若有稳定记录编号，应保留去重检查；仅确实没有编号时使用 `--record none`。

## 数学定义

设参与评价的物理电芯数为 $N$，电芯 $i$ 含 $n_i$ 条记录。模型分支 $m$ 的单电芯 MAE 为：

$$
E_i^{(m)}=\frac{1}{n_i}\sum_{j=1}^{n_i}\left|y_{ij}-\hat{y}_{ij}^{(m)}\right|.
$$

逐记录 MAE 与电芯等权 MAE 分别为：

$$
L_{\mathrm{record}}^{(m)}=\frac{\sum_{i=1}^{N}n_i E_i^{(m)}}{\sum_{i=1}^{N}n_i},
$$

$$
L_{\mathrm{cell}}^{(m)}=\frac{1}{N}\sum_{i=1}^{N}E_i^{(m)}.
$$

设 $d_i=E_i^{(\mathrm{history})}-E_i^{(\mathrm{baseline})}$。负值表示容量历史降低误差；正值表示增加误差。两种评价口径的增量为：

$$
\Delta_{\mathrm{record}}=\frac{\sum_i n_i d_i}{\sum_i n_i},\qquad
\Delta_{\mathrm{cell}}=\frac{1}{N}\sum_i d_i.
$$

两者的非零符号相反时才报告方向反转（程序采用微小的数值容差）。对物理电芯计算总体协方差时，有精确恒等式：

$$
\Delta_{\mathrm{record}}-\Delta_{\mathrm{cell}}=
\frac{\operatorname{Cov}_{\mathrm{cells}}(n_i,d_i)}{\operatorname{Mean}_{\mathrm{cells}}(n_i)}.
$$

这一等式描述的是给定样本中的算术关系，**不能推断记录数导致模型误差变化**。

## 输出文件

每次运行将在 `--out` 指定目录生成：

- `summary.json`：总体误差、误差增量、方向反转、计数及恒等式。
- `per_cell.csv`：每芯有效记录数及两模型误差。
- `record_counts.csv`：每芯观测数量分布。

## 自动化测试

```bash
python -m unittest discover -s tests -v
```

测试覆盖方向反转、数值恒等式、单位换算、异常输入、重复编号、缺失值和 KIT 示例。`v0.1.2` 修复了原本指向**没有公开的 `output/` 文件**的测试，现在改用公开的 `examples/kit_*_primary_3744.csv`。GitHub Actions 会在推送和拉取请求时，在 Python 3.10、3.11、3.12 环境下执行测试。实际是否通过应查看 GitHub **Actions** 页面，不能仅凭已配置就宣称通过。

## 数据来源与复现范围

示例预测源自 **Luh 与 Blank** 的 KIT 电池老化数据（结果数据第2版），DOI：[10.35097/1969](https://doi.org/10.35097/1969)。该来源数据使用 **CC BY 4.0**；仓库中的文件是**派生预测结果**，不是新测量数据，来源署名及变更说明见 [DATA_PROVENANCE.md](DATA_PROVENANCE.md)。

相关论文还使用 Stanford 外部数据（DOI：[10.17605/OSF.IO/J2SN4](https://doi.org/10.17605/OSF.IO/J2SN4)），但**本公开仓库未提供 Stanford 原始文件和外部验证代码**。外部下一次容量预测不等于在 Stanford 数据上重复证实了 KIT 的回顾性权重反转。

该审计工具不核查原模型的数据划分是否泄漏，不从头训练模型、不重新生成论文全部层级置信区间，也不作因果推断或电池安全决策。已归档的 v0.1.1 是固定的历史快照；更新 `main` **不会改变**其 Zenodo 归档内容。

## 许可证与引用

原创软件代码按 [MIT](LICENSE) 许可发布，来源于 KIT 的派生示例还需要遵守其原始数据的 CC BY 4.0 许可和署名要求。详情见 [数据来源说明](DATA_PROVENANCE.md)。

当前源码的引用元数据见 [CITATION.cff](CITATION.cff)。**只有在 v0.1.2 正式生成版本专属 DOI 后，才将其填写为新版 DOI**。使用历史 v0.1.1 代码时，引用 [v0.1.1 归档 DOI](https://doi.org/10.5281/zenodo.24641678)。
