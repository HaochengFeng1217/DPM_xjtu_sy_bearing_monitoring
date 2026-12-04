# XJTU-SY 轴承状态监测

[![English](figures/languages/en.svg)](README.md) [![Deutsch](figures/languages/de.svg)](README.de.md) [![中文](figures/languages/zh-active.svg)](README.zh-CN.md)

HSBI · 诊断与预测性维护 · 2026/27 冬季学期

**何时出现持续异常？哪些证据支持故障判断？距离最后一次测量还有多久？** 本项目比较同一工况（35 Hz、12 kN）下五只轴承的状态监测、诊断与 RUL 方法。

## 最终交付

| 文件 | 内容 |
| --- | --- |
| [DPM_Final.ipynb](notebooks/DPM_Final.ipynb) | 德语最终 Notebook，含 CRISP-DM、全部实验、综合案例及内嵌数据 |
| [中文结果报告](docs/final-report.zh-CN.md) · [English](docs/final-report.md) · [Deutsch](docs/final-report.de.md) | 可直接在 GitHub 阅读的图表与讨论 |
| [15 分钟德语展示](docs/presentation.de.md) | 三人分工、展示流程、图表和可能的提问 |
| [结果文件](results/README.md) | 七张复算 CSV 表和六张图 |

## 主要结果

| 指标 | 结果 |
| --- | --- |
| 数据 | 616 段观测、6 个特征、5 只轴承；按轴承留一 |
| 初始异常比例 | RMS 20%、原始 SOM 100%、校准 SOM 32% |
| RUL 总体 MAE | 中位数基线 **37.79 分钟**；轨迹匹配 **32.93 分钟** |
| 综合案例 | Bearing1_2：校准 SOM 第 12 分钟报警，RMS 第 40 分钟报警，第 160 分钟末次观测 |

![异常检测比较](figures/final/anomaly_overview.png)

![RUL 误差比较](figures/final/rul_mae.png)

轨迹匹配使五只轴承等权总体 MAE 下降约 12.9%，但仅两只轴承改善。SOM 校准是探索性实验；无逐时刻健康标签，初期异常比例不能称作真实误报率。

## 分工与原始成果

| 成员 | 已完成贡献 |
| --- | --- |
| Haocheng Feng | [01 · 数据与特征](docs/01_data_and_features.zh-CN.md) · [Notebook](notebooks/01_data_and_features.zh-CN.ipynb)：预处理、验证与最终整合 |
| Sihan Liu | [02 · 异常检测与诊断](notebooks/02_anomaly_detection.de.ipynb)：RMS、SOM、校准与诊断 |
| Zhenning Yu | [03 · RUL](notebooks/03_rul.de.ipynb)：中位数基线、轨迹匹配、MAE |

02 和 03 原始完成版为德语；三语结果报告可从首页进入。

## 本地运行

建议使用独立的 Python 3.12 环境，在仓库根目录运行：

```bash
python -m pip install -r requirements.txt
python scripts/bearing_data.py
python -m scripts.project_report
python -m unittest discover -s tests
python -m jupyter lab notebooks/DPM_Final.ipynb
```

最终 Notebook 可脱离仓库独立运行：内嵌四张经过校验的预处理数据表。现有模型实验不需要原始波形下载。[四张表](data/README.md) · [字段及复现说明](docs/data-dictionary.zh-CN.md) · [模型源码](scripts/project_models.py)。

## 评价规则

- 每折使用四只完整轴承训练、留一只测试；模型参数与缩放只用训练数据，RUL 只使用截至预测时点的测试观测。
- 测试终点仅用于事后评价，不作为模型输入。
- 试验后记录的损坏部位不能用于证明损伤起点；单一工况的结论不直接推广到其他工况。

数据来源：[XJTU-SY 作者说明与试验表](https://biaowang.tech/xjtu-sy-bearing-datasets/) · [Wang 等 (2020)](https://doi.org/10.1109/TR.2018.2882682)。
