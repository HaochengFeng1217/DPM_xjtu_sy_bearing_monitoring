# XJTU-SY 轴承状态监测——最终结果

**项目成员：** Haocheng Feng、Sihan Liu、Zhenning Yu
HSBI · 诊断与预测性维护 · 2026/27 冬季学期

[English](final-report.md) · [Deutsch（完整报告）](final-report.de.md) · **中文**

[最终可运行 Notebook（德语）](../notebooks/DPM_Final.ipynb) · [15 分钟德语展示](presentation.de.md) · [全部结果与文件](../results/README.md)

## CRISP-DM 与数据——Haocheng Feng

项目回答三个问题：何时出现持续异常、还剩多少时间、哪些证据支持可能的故障原因。采用 CRISP-DM：理解维护目标、了解数据、预处理、建模、评价以及讨论部署。原始 SOM 过度敏感，因此探索独立校准并重新评价。没有进行实际工业部署。

同一工况 **35 Hz / 12 kN** 的五只真实试验轴承，共 616 段测量。每分钟开始一段 1.28 秒的两通道记录，采样率 25.6 kHz。每方向提取 RMS、Pearson 峰度、1–5 kHz 频带功率；时间轴从零开始。每折留下一整只轴承作测试，其余四只训练。模型与缩放不使用测试轴承数据；RUL 不使用未来测试记录。终点为末次观测。本轮校验预处理表，不重新提取原始振动信号。

![RMS 轨迹](../figures/final/data_rms.png)

[预处理数据](../data/README.md) · [提取脚本](../scripts/extract_features.py)

## 异常检测——Sihan Liu

RMS 用训练轴承各自前十次参考观测确定各方向阈值：均值加三倍样本标准差。SOM 用六个标准化特征训练 5×5 神经元，以训练量化误差第 95 百分位设定阈值。校准方案使用三只训练轴承学习、另一只训练轴承独立校准。连续三次超阈值，在第三次观测确认报警。

| 轴承 | RMS | 原始 SOM | 校准 SOM | 末次观测 |
| --- | ---: | ---: | ---: | ---: |
| Bearing1_1 | 80 | 2 | 15 | 122 |
| Bearing1_2 | 40 | 2 | 12 | 160 |
| Bearing1_3 | 96 | 2 | 42 | 157 |
| Bearing1_4 | — | 2 | — | 121 |
| Bearing1_5 | 2 | 2 | 2 | 51 |

单位为分钟；— 表示没有确认报警。

![报警比较](../figures/final/anomaly_overview.png)

前十次测试测量中的平均异常比例：RMS 20%、原始 SOM 100%、校准 SOM 32%。校准减少了早期异常标记，但训练数据与缩放也发生变化，且该方案是看过原始结果后探索的。没有逐时刻健康标签，不能将早期异常比例称作真实误报率。

## RUL——Zhenning Yu

基线是训练轴承末次观测分钟的中位数减去当前时间，最低为零。轨迹匹配使用最近五个 RMS 对，根据训练标准差缩放，在每只训练轴承历史中寻找最近窗口，取四个历史 RUL 的中位数。两种方法共用 596 个预测时点。

| 轴承 | 预测点 | 基线 MAE（分钟） | 匹配 MAE（分钟） |
| --- | ---: | ---: | ---: |
| Bearing1_1 | 119 | 17.00 | 19.94 |
| Bearing1_2 | 157 | 33.66 | 54.25 |
| Bearing1_3 | 154 | 31.29 | 11.74 |
| Bearing1_4 | 118 | 18.50 | 62.12 |
| Bearing1_5 | 48 | 88.50 | 16.58 |
| **总体** | **596** | **37.79** | **32.93** |

![RUL 误差](../figures/final/rul_mae.png)

五只轴承等权的总体 MAE 降低约 12.9%，但匹配法只在两只轴承上更好。相似的 RMS 不一定意味着相似的剩余寿命。

[五只轴承的预测轨迹](../figures/final/rul_trajectories.png) · [各阶段误差](../results/rul_phase_mae.csv)

## 综合诊断案例——Bearing1_2

![诊断特征](../figures/final/diagnosis.png)

校准 SOM 在第 12 分钟确认报警，垂直峰度和水平峰度对量化误差平方分别贡献 78.34% 和 13.53%。RMS 在第 40 分钟确认报警，主要来自垂直 RMS。试验后记录为外圈损伤。特征贡献解释模型决策，并不证明损伤原因或起始时间。

| 事件 | 当前分钟 | 真实 RUL | 基线预测 | 匹配预测 |
| --- | ---: | ---: | ---: | ---: |
| 校准 SOM | 12 | 148 | 109.5 | 65.5 |
| RMS | 40 | 120 | 81.5 | 45 |
| 末次观测 | 160 | 0 | 0 | 0 |

![报警时的 RUL](../figures/final/case_rul.png)

## 结论

提前报警不代表 RUL 准确或者故障原因确定。五只轴承、单一工况、假设的初始健康参考及缺少明确损伤起点限制了推广。实际应用可用报警提示检查，用 RUL 作有不确定性的维护计划参考；更明确的故障定位需要原始波形和特征故障频率。

[完整德文报告](final-report.de.md) · [演讲页](presentation.de.md) · [模型源码](../scripts/project_models.py) · [测试](../tests/test_project_models.py)。

数据来源：[XJTU-SY 作者说明](https://biaowang.tech/xjtu-sy-bearing-datasets/) · [Wang 等（2020）](https://doi.org/10.1109/TR.2018.2882682) · HSBI DPM 任务书和第一章。
