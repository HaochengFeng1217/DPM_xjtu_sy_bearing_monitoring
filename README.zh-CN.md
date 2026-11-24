# XJTU-SY 轴承状态监测

[![English](figures/languages/en.svg)](README.md) [![Deutsch](figures/languages/de.svg)](README.de.md) [![中文](figures/languages/zh-active.svg)](README.zh-CN.md)

HSBI · Diagnose und Predictive Maintenance · 课程项目

本项目使用 XJTU-SY 滚动轴承的振动记录，研究两个问题：**何时出现持续的异常变化？根据当前已观测的轨迹，距离本次试验终点还有多久？**

## 小组成员

| 成员 | 分工 |
|---|---|
| Haocheng Feng | 数据整理、特征提取及最终 Notebook 整合 |
| Sihan Liu | 异常检测与解释：RMS 基线、SOM 及特征贡献分析 |
| Zhenning Yu | 剩余寿命估计（RUL）：寿命中位数基线、轨迹匹配及误差分析 |

## 目前成果

已整理 **35 Hz / 12 kN 工况的 5 只轴承、616 次测量**。每次测量分别从水平和垂直通道提取 RMS、峰度和 1–5 kHz 频带功率。下图展示五只轴承的 RMS 全程变化；圆点是各自最后一条记录，不是模型给出的报警时刻。

![五只轴承的水平及垂直 RMS 曲线](figures/rms_all_bearings.png)

| 阶段 | 进度 | 入口 |
|---|---|---|
| 数据与特征 | 已完成 | [数据 Notebook](notebooks/01_data_and_features.zh-CN.ipynb) · [字段说明](docs/data-dictionary.zh-CN.md) |
| 异常检测 | 待组员接入 | [RMS 基线与 SOM 实验入口](notebooks/02_anomaly_detection.zh-CN.ipynb) |
| 剩余寿命估计（RUL） | 待组员接入 | [寿命中位数基线与轨迹匹配入口](notebooks/03_rul.zh-CN.ipynb) |

## 下一步

- 实现 RMS 基线与 SOM 检测，明确持续报警规则，并解释各特征对报警的贡献。
- 对比寿命中位数基线与轨迹匹配，报告每只轴承及总体的 RUL 平均绝对误差（MAE）。
- 整合为最终 Notebook，保留可复现输出并讨论方法局限。

## 运行与协作

建议为本项目使用独立的 Python 环境。英文 Notebook 作为主要实现；更新方法和结果时，同步维护德语和中文版本。

1. 克隆或更新仓库。[预处理数据](data/README.md) 已放在 `data/`：[features.csv](data/features.csv)、[folds.csv](data/folds.csv) 和 [endpoints.csv](data/endpoints.csv)。Notebook 会直接读取。仓库不含原始振动记录；安装依赖后，也可从原始数据运行 `python scripts/extract_features.py /path/to/35Hz12kN --out data` 重新生成。
2. 在仓库根目录运行 `python -m pip install -r requirements.txt`，然后运行 `jupyter lab`。
3. 从 01 Notebook 开始。两位组员分别在各自分支完善 02 或 03，提交可运行代码、核心图表和简短解读。整合前从空白内核运行全部单元。

两项建模任务共用同一组 **按轴承留一** 的划分：每折 4 只训练、1 只测试。预处理和阈值仅从训练轴承拟合。RUL 的评估终点是最后一条试验记录；首次异常报警并不代表失效。当前只评估一个工况，不能据此推断跨工况表现。

数据来源：[XJTU-SY 作者说明](https://biaowang.tech/xjtu-sy-bearing-datasets/) · [原论文 DOI](https://doi.org/10.1109/TR.2018.2882682)
