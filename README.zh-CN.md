# XJTU-SY 轴承状态监测

[![English](figures/languages/en.svg)](README.md) [![Deutsch](figures/languages/de.svg)](README.de.md) [![中文](figures/languages/zh-active.svg)](README.zh-CN.md)

**振动从何时起持续异常？哪些变化支持对故障原因的判断？只看当时已有的数据，距离最后一次测量还有多久？** 本 HSBI 诊断与预测性维护课程项目研究 XJTU-SY 数据集中同一工况（35 Hz、12 kN）的五只轴承。

[从数据 Notebook 开始](notebooks/01_data_and_features.zh-CN.ipynb) · [查看四张 CSV 表](data/) · [查询特征定义](docs/data-dictionary.zh-CN.md)

## 先读懂这张图

共有 **616 段记录**，每分钟开始一段，每段包含 1.28 秒的水平和垂直振动信号。两个方向各提取 RMS（均方根）、Pearson 峰度和 1–5 kHz 频带功率。下图上下两个子图使用相同的纵轴刻度。圆点只表示各轴承最后一次观测，不表示检测到了故障。

![五只轴承的水平和垂直 RMS 轨迹，圆点标出各自最后一次观测](figures/rms_all_bearings.png)

## 三个人分别交什么？

| 成员 | 交付内容 | 当前状态 |
|---|---|---|
| Haocheng Feng | [01 · 数据与特征](notebooks/01_data_and_features.zh-CN.ipynb)：四张核对过的表、特征定义、RMS 轨迹和五组按轴承划分的训练／测试集。收到 02、03 的结果后，整合最终 Notebook。 | 数据已就绪；最终整合待完成 |
| Sihan Liu | [02 · 异常检测与诊断](notebooks/02_anomaly_detection.zh-CN.ipynb)：比较 RMS 阈值和自组织映射（SOM），定义持续报警；选一只测试轴承，用报警前后的特征变化和试验后损伤记录解释案例。 | 已有实验提纲 |
| Zhenning Yu | [03 · 剩余寿命预测（RUL）](notebooks/03_rul.zh-CN.ipynb)：在同一组预测时点比较训练轴承寿命中位数基线与轨迹匹配，交付逐轴承 MAE 和五只轴承的等权平均。 | 已有实验提纲 |

最终展示沿着同一只测试轴承讲：**哪一分钟确认报警？当时两种方法各预测还剩多久？哪些证据支持故障判断？** 如果没有确认报警，就如实说明。把预测当时能看到的信息与试验结束后才获得的证据分开写。

## 在本地运行

克隆仓库后，在项目根目录使用独立的 Python 环境运行：

```bash
python -m pip install -r requirements.txt
python scripts/bearing_data.py
python -m jupyter lab notebooks/01_data_and_features.zh-CN.ipynb
```

数据检查只需 Python 标准库，核对测量键、分钟轴、特征数值、训练／测试划分、终点、损伤部位和源文件统计。运行 Notebook 直接使用仓库里的四张表，不需要下载原始波形。若要从波形重新提取，见[复现说明](docs/data-dictionary.zh-CN.md)。数值和数据完整性测试命令：`python -m unittest discover -s tests`。

## 两项实验共用的评价规则

- **按轴承划分。** 每折用四只完整轴承训练，留一只测试。缩放、阈值和模型参数只用训练轴承确定；预测时，只用测试轴承截至当前时点的观测。
- **终点不当输入。** RUL 目标（分钟）为 `end_elapsed_minutes - elapsed_minutes`。例如，123 条记录的末条在第 122 分钟，其 RUL 为零。测试轴承的终点只在预测后用于评分。
- **损伤记录是事后证据。** 它说明试验后发现哪个部位损坏，不能给出损伤开始的分钟。本项目只覆盖一个工况，无法据此推断其他转速或载荷下的表现。

模型在英文 Notebook 中开发，同步更新德文和中文版本，合并前从新内核运行全部单元。

数据来源：[作者说明及试验表](https://biaowang.tech/xjtu-sy-bearing-datasets/) · [Wang 等发表于 IEEE Transactions on Reliability 的论文](https://doi.org/10.1109/TR.2018.2882682)。
