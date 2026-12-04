# 01 · 数据与特征

**负责人：** Haocheng Feng · **项目成员：** Haocheng Feng、Sihan Liu、Zhenning Yu

[English](01_data_and_features.md) · [Deutsch](01_data_and_features.de.md) · **中文**

[打开可运行的 Notebook](../notebooks/01_data_and_features.zh-CN.ipynb) · [预处理 CSV 文件](../data/README.md) · [项目首页](../README.zh-CN.md)

每行概括**一段 1.28 秒的振动记录**。水平和垂直两路以 25.6 kHz 同步采样，每分钟开始一段新记录。因此，第 1 分钟是第二段记录，并不是连续信号中的第二个采样点。

## 1 · 先核对实验输入

逐只轴承核对时间轴、试验终点和源文件数；每只轴承必须恰好留作一次测试，其余四只用于训练。以零为起点，123 条记录的最后一条在第 122 分钟。

| 轴承 | 记录数 | 终点分钟 | 测试折 |
| --- | ---: | ---: | --- |
| `Bearing1_1` | 123 | 122 | `fold_1` |
| `Bearing1_2` | 161 | 160 | `fold_2` |
| `Bearing1_3` | 158 | 157 | `fold_3` |
| `Bearing1_4` | 122 | 121 | `fold_4` |
| `Bearing1_5` | 52 | 51 | `fold_5` |

共 616 次测量；四张表核对一致。

## 2 · 读懂一行数据

下面是 `Bearing1_1` 第 0 分钟的六个特征。RMS 描述整体振动幅值，Pearson 峰度对尖峰冲击敏感，频带功率描述所选频段对均方值的贡献。两项实验可使用 `FEATURE_COLUMNS` 获取同一列顺序。水平与垂直方向的变化不一定相同。

| 特征 | 数值 |
| --- | ---: |
| `rms_horizontal` | 0.5639 |
| `rms_vertical` | 0.5605 |
| `kurtosis_horizontal` | 3.0714 |
| `kurtosis_vertical` | 2.9753 |
| `bandpower_1_5khz_horizontal` | 0.1739 |
| `bandpower_1_5khz_vertical` | 0.1221 |

## 3 · 沿时间对比两个方向

![五只轴承的水平和垂直 RMS 轨迹，圆点为各自最后一次观测。](../figures/rms_all_bearings.png)

两个子图使用同一纵轴刻度。`Bearing1_2` 最后一条记录的垂直 RMS 为 **11.60**，水平 RMS 为 **6.96**（原信号单位）。`Bearing1_5` 到**第 51 分钟**就结束，而 `Bearing1_2` 到**第 160 分钟**才结束。圆点只标记末次观测；不能据此判断首次报警或损伤起点。

[接下来：异常检测与诊断](../notebooks/02_anomaly_detection.de.ipynb) · [接下来：RUL 评估](../notebooks/03_rul.de.ipynb) · [特征定义与原始数据复现](data-dictionary.zh-CN.md)

<details>
<summary>Python 源码</summary>

```python
from pathlib import Path
import sys

ROOT = next(p for p in (Path.cwd(), *Path.cwd().parents)
            if (p / "scripts" / "bearing_data.py").is_file())
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.bearing_data import FEATURE_COLUMNS, load_inputs

features, folds = load_inputs(ROOT / "data")
```

```python
from scripts.bearing_data import validate_prepared

summary = validate_prepared(ROOT / "data")
print('轴承           记录数      终点分钟     测试折')
for bearing, records, last_minute, test_fold in summary:
    print(f"{bearing:<12} {records:>7} {last_minute:>11}   {test_fold}")
print('共 {} 次测量；四张表核对一致。'.format(sum(row[1] for row in summary)))
```

```python
row = next(r for r in features if r["bearing_id"] == "Bearing1_1" and r["measurement_idx"] == 0)
for key in FEATURE_COLUMNS:
    print(f"{key:28s} {row[key]:.4f}")
```

```python
from io import BytesIO
from IPython.display import Image, display
from scripts.extract_features import rms_figure

buffer = BytesIO()
rms_figure(features).savefig(buffer, format="png", dpi=160)
display(Image(data=buffer.getvalue(), alt='五只轴承的水平和垂直 RMS 轨迹，圆点为各自最后一次观测。'))
```

</details>
