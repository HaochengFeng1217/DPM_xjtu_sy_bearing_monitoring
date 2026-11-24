# XJTU-SY · 正式数据交接（35 Hz / 12 kN）

[English](data-dictionary.md) · [Deutsch](data-dictionary.de.md) · [项目首页](../README.zh-CN.md) · **中文**

两项实验共用该工况的全部 5 只轴承，使用同一组特征和按轴承划分的训练、测试集。

## 文件

| 文件 | 用途 |
|---|---|
| [features.csv](../data/features.csv) | 616 行，每行是一只轴承的一次振动测量。包含标识、时间和六个振动特征。 |
| [folds.csv](../data/folds.csv) | 长表，每行一个折中的一个轴承，`role` 为 `train` 或 `test`。共 5 折，每折 4 只训练、1 只测试。 |
| [endpoints.csv](../data/endpoints.csv) | 每只轴承的测量次数、最后一条记录索引、相对第一条记录的终点分钟数、作者报告的损伤部位。仅供标签、评分及案例解释。 |
| [data_quality.csv](../data/data_quality.csv) | 按轴承记录预期、实际和通过检查的源文件数量。 |
| [rms_all_bearings.png](../figures/rms_all_bearings.png) | 水平和垂直 RMS 的全程对比；圆点是各试验最后一条记录，不是报警时刻。 |
| [extract_features.py](../scripts/extract_features.py) | 从原始 CSV 复现所有表和图。 |
| [bearing_data.py](../scripts/bearing_data.py) | 读取并检查四张预处理数据表。 |

## 特征和时间

- `bearing_id`、`condition` 是标识。`measurement_idx` 从 0 起对应原始 `1.csv`；文件按编号排序。作者说明记录间隔为 1 分钟，故 `elapsed_minutes = measurement_idx × 1`。
- `rms_horizontal/vertical`：各方向原始信号的平方均值开根，保留原始量纲。所有计算用原始信号，未在单个窗口内做标准化。
- `kurtosis_horizontal/vertical`：各方向中心四阶矩除以方差平方，即 Pearson 峰度（不减 3）。对尖峰和冲击敏感，无量纲。
- `bandpower_1_5khz_horizontal/vertical`：各方向去均值、乘 Hann 窗后，用单边实数 FFT 统计 [1, 5) kHz 的平均平方功率，按窗能量校正，单位为原始信号量纲的平方。该固定宽频带仅作探索性特征，不等于某种故障特征频率。25.6 kHz 是每个振动窗口内部的采样率，不能与每分钟一次的记录间隔混淆。

## B 与 C 接入约定

按 `fold_id` 从 `folds.csv` 取训练和测试轴承编号，用编号筛选 `features.csv`。仅使用 RMS、峰度和频带功率六列作为振动特征；不把轴承 ID、试验终点、损伤部位、绝对测量索引送进 SOM。C 可以单独使用相对分钟数计算已运行时间和剩余时间。缩放、阈值、参数选择仅使用当前折训练数据；如需要调参，在当前训练轴承内做验证。

C 在预测时点仅用该测试轴承截至当时的窗口。预测完成后再用测试轴承的 `end_elapsed_minutes - elapsed_minutes` 评分；最后一次测量的目标 RUL 为 0。官方文件数与公开文献报告的寿命数值不应混作从第一个采样点起的时间：例如 123 条记录按零起点计，末条在第 122 分钟。没有逐时刻故障起点标注，部位标签是试验后的部件观察，不是每条记录的标签。

## 复现

安装 numpy 和 matplotlib。下例的输入是解压后的工况目录，其下应包含 Bearing1_1 至 Bearing1_5：

```bash
python scripts/extract_features.py /path/to/35Hz12kN --out data --figure figures/rms_all_bearings.png
```

数据与参数：[作者说明及试验表](https://biaowang.tech/xjtu-sy-bearing-datasets/)，原始 ZIP 从 [Hugging Face 镜像](https://huggingface.co/datasets/DavidNguyen/XJTU-SY_Bearing_Datasets/blob/main/XJTU-SY_Bearing_Datasets.zip)按需提取。文献：B. Wang 等，IEEE Transactions on Reliability 69(1), 401–412 (2020)，[DOI 10.1109/TR.2018.2882682](https://doi.org/10.1109/TR.2018.2882682)。
