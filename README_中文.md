# weighting-audit（容量历史评价单位审计工具）v0.1.1

**状态：已完成本地自动化验证，尚未在公开平台发布。** 不存在可填入论文的 GitHub / Zenodo DOI。

## 能做什么
输入同一批测试记录的真实容量、无历史模型预测、带历史模型预测、物理电芯编号和记录ID；自动计算逐记录平均绝对误差（record-weighted MAE）、先逐芯平均再对电芯等权平均的误差（cell-equally weighted MAE），以及两种方式下“加入容量历史后的误差变化”。增量正数表示误差增加。若两者增量严格一正一负，报告方向反转。程序同时输出逐芯误差、每芯记录数及精确的权重差异恒等式。

**注意：工具本身不训练模型，也不能自动判断泄漏、显著性、物理因果机制、停止测量的原因或电池是否安全。** 两种加权方式对应不同的评价对象，不存在天然唯一正确的方式。

## Mac 本地运行
```bash
unzip weighting-audit-v0.1.1.zip
cd weighting-audit-v0.1.1
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test,plot,statistics]'
python -m unittest discover -s tests -v
weighting-audit examples/kit_rf_original_3744.csv --out audit_results/original_rf
weighting-audit examples/kit_rf_primary_3744.csv --out audit_results/rf_primary
```

输出中 `record_delta_mAh < 0` 且 `cell_delta_mAh > 0` 表示一条记录平均看起来改善，但每芯等权评价下变差。所有误差单位统一为 mAh；不同输入列若采用不同容量单位，必须显式指定 `--truth-unit/--baseline-unit/--history-unit`，工具不会猜测使用者是否填错单位。

## 实验复现
- `research/refit_primary_omit_mode.py`：主分析移除模式/profile输入，重新训练 RF/Ridge，输出四种主要 MAE。
- `research/bootstrap_primary_omit_mode.py`：对条件、物理电芯进行层级重采样并完整训练 100 次，输出对应主协议的不确定性区间。
- `analysis_observation.py`：逐芯误差增量与样本数/容量检查间隔的 Spearman 关联及按工况重采样区间。
- `research/describe_and_plot.py`、`research/plot_workflow.py`：从实际计算结果生成 SVG/PDF/高清 PNG 期刊图。
- `tests/`：13 项测试，包括原先的 KIT 复现测试及新的主协议数值回归测试。
- `input/`：源于公开 KIT 数据的派生分析输入（不是新做实验），详情见 DOI: 10.35097/1969；再利用时应遵守源数据的许可和署名要求。

完整英文说明和限制详见 `README.md`。论文提交前仍需作者核实通讯邮箱、基金、软件仓库、数据许可及期刊规定的声明。

**与论文主结果对应的是** `examples/kit_rf_primary_3744.csv` 和 `examples/kit_ridge_primary_3744.csv`。旧的 `kit_*_omit_mode_3744.csv` 属于先前归档的同类敏感性重训，两批模型输出不能交叉拼接置信区间。


## 可追溯的原始记录重建和外部验证

`research/verify_raw_kit_reconstruction.py` 可在用户自行下载、解压的 KIT 原始结果目录上重建三频容量—阻抗匹配，并核查 3,744 个唯一记录键和14个关键数值字段。大型原始压缩包不包含在本次轻量代码包内。命令用法详见英文 README。

`external_validation/` 含 Stanford 公开数据的整理输入、预测脚本、固定趋势规则及结果，已在单独目录执行复核。两套数据任务定义不同：Stanford 支持时间基线外部压力测试，不等于 KIT 回顾性权重反转的跨实验室重复验证。

测试版本为 0.1.1，20项自动化测试已通过。通讯邮箱已同步为 `linlongprofessor@outlook.com`。作者、基金、利益冲突、数据许可和公开链接仍须投稿前确认。

## 投稿终审与公开前说明

正式中英文论文、逐项核查报告见 `article/`。图1采用灰蓝与低饱和橙色，由 `research/plot_workflow.py` 绘制，导出 PNG/SVG/PDF。正式 GitHub Release 地址和 Zenodo DOI 均尚未生成，投稿时必须用真实链接补充。原始公开数据再分发授权需要作者自行核实。

哈希清单验证的是打包时的固定文件。图1在同一Matplotlib版本下尽量生成确定性文件；更换绘图库版本时可能产生视觉一致但字节不同的图像。
