# XJTU-SY 轴承状态监测与剩余寿命预测

[![English](figures/languages/en.svg)](README.md) [![Deutsch](figures/languages/de.svg)](README.de.md) [![中文](figures/languages/zh-active.svg)](README.zh-CN.md)

**HSBI · 诊断与预测性维护 · 2026/27 冬季学期**
Prof. Dr. Alexander Maier · Haocheng Feng · Sihan Liu · Zhenning Yu

何时出现持续异常？哪些证据支持故障判断？距离最后一次测量还有多久？本项目比较同一工况下五只真实试验轴承的状态监测、诊断与 RUL 方法。

> **教授检阅入口：** [德语项目总览](README.de.md) · [最终 Notebook](notebooks/DPM_Final.ipynb) · [完整德语报告](docs/final-report.de.md) · [最终 PPT](presentation/DPM_XJTU_SY_Presentation.pptx)

## 最终交付

| 文件 | 内容 |
| --- | --- |
| **[DPM_Final.ipynb](notebooks/DPM_Final.ipynb)** | 核心交付：可运行的德语 Notebook，含 CRISP-DM、全部实验、综合案例、评价及内嵌数据。 |
| [德语完整报告](docs/final-report.de.md) · [English](docs/final-report.md) · [中文报告](docs/final-report.zh-CN.md) | 浏览器可直接阅读的方法、结果、挑战、解释和局限；Notebook 预览失败时也能检阅。 |
| [最终演讲 PPTX](presentation/DPM_XJTU_SY_Presentation.pptx) · [德语演讲概览](docs/presentation.de.md) | 20 页德语演示，15–20 分钟，支持 PowerPoint/WPS 下载，含德语演讲稿及中文备注。 |
| [结果与图表](results/README.md) | 七张复算 CSV 表及六张图，直接链接到实验依据。 |

## 主要结果

| 数据与评价 | 异常检测 | 剩余寿命（RUL） |
| --- | --- | --- |
| **5 只轴承** · 616 段测量 | **100% → 32%** | **37.79 → 32.93 分钟** |
| 35 Hz / 12 kN；6 个特征；5 次轴承留一验证 | 原始 → 校准 SOM 的初期异常比例（RMS：20%） | 5 只轴承等权 MAE（中位数基线 → 轨迹匹配） |

| RUL 评价口径 | 中位数基线 | RMS 轨迹匹配 |
| --- | ---: | ---: |
| 五只轴承等权 | 37.79 分钟 | **32.93 分钟** |
| 596 个预测时点等权 | **31.14 分钟** | 34.94 分钟 |

轨迹匹配使轴承等权 MAE 降低约 12.9%，但仅两只轴承改善，方法排序随加权方式改变。SOM 校准是探索性实验；无逐时刻健康标签，初期异常比例不能称作真实误报率。

**综合案例 Bearing1_2：** 校准 SOM 第 12 分钟确认报警，RMS 第 40 分钟确认报警，第 160 分钟为末次观测。两个报警时刻的 RUL 均被两种方法低估。特征贡献解释模型决策；外圈损伤是试验后的记录。[案例数据](results/integrated_case.csv)。

<details>
<summary><strong>查看关键图表</strong></summary>

![异常检测比较](figures/final/anomaly_overview.png)

![RUL 误差比较](figures/final/rul_mae.png)

[所有图表与结果](results/README.md)

</details>

## 分工与原始成果

| 部分 | 成员 | 原始贡献 |
| --- | --- | --- |
| 01 · 数据与特征 | Haocheng Feng | [Notebook](notebooks/01_data_and_features.zh-CN.ipynb) · [文档](docs/01_data_and_features.zh-CN.md)：预处理、特征提取与校验 |
| 02 · 异常检测与诊断 | Sihan Liu | [Notebook](notebooks/02_anomaly_detection.de.ipynb)：RMS、SOM、校准、诊断 |
| 03 · 剩余寿命 | Zhenning Yu | [Notebook](notebooks/03_rul.de.ipynb)：中位数基线、轨迹匹配、MAE |
| 04 · 最终整合 | Haocheng Feng | [最终 Notebook](notebooks/DPM_Final.ipynb) · [综合案例与结论](docs/final-report.de.md#6-diagnose-und-integrierte-fallstudie--bearing1_2)：统一评价规则及结果解释 |

最终报告以 [results/](results/README.md) 中的汇总结果为准；[anomaly_results/](anomaly_results/) 保留独立异常检测结果。[Notebook 目录](notebooks/) 保留已有语言版本。

## 本地运行

建议使用独立 Python 3.12 环境。在仓库根目录执行：

```bash
python -m pip install -r requirements.txt
python scripts/bearing_data.py
python -m scripts.project_report
python -m unittest discover -s tests
python -m jupyter lab notebooks/DPM_Final.ipynb
```

也可以下载 [最终 Notebook](notebooks/DPM_Final.ipynb)，安装依赖后在 JupyterLab 中运行全部单元格。内嵌四张经过校验的预处理 CSV，模型实验无需下载原始波形。

[依赖](requirements.txt) · [预处理数据](data/README.md) · [数据字典](docs/data-dictionary.zh-CN.md) · [模型源码](scripts/project_models.py) · [测试](tests/)

## 评价规则与局限

- 每折四只完整轴承训练、留一只测试；缩放与阈值仅使用训练数据，RUL 预测仅使用当前及之前的测试观测。
- 测试终点用于事后评价，损伤部位和终点均不作为预测输入。
- 无逐时刻健康标签及明确损伤起点，不能可靠计算 Accuracy、F1 或真实误报率。五只轴承、单一工况无法证明工业环境中的泛化能力。

**数据来源：** [XJTU-SY 作者说明与试验表](https://biaowang.tech/xjtu-sy-bearing-datasets/) · [Wang 等（2020），IEEE Transactions on Reliability](https://doi.org/10.1109/TR.2018.2882682) · HSBI DPM 任务书与 CRISP-DM 课程材料。
