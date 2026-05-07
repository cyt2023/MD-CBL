# MD-CBL：城市电动出行充电调度数据准备

[English README](README.md)

本仓库包含城市电动出行创业项目的 Step 3：Data Selection & Preparation。项目目标是为共享出行 / 租赁 EV 车队运营商准备建模数据，用于后续构建数据驱动的充电调度工具。

未来的调度工具希望帮助运营方判断：

- 哪些 EV 应该优先充电
- 什么时候充电
- 在哪里充电
- 充多久
- 如何在保证车辆可用性的同时降低电价成本和充电拥堵

当前仓库重点是数据准备、特征构建、报告和可视化。它支持一个基于 proxy 的充电决策环境，结合了出行需求、共享出行 hub、现有充电基础设施、电力负荷、电网拥堵和电价信息。它还不是完整的单车级优化调度模型。

## 选用数据集

本项目现在使用 Dataset 1、2、3、5、6、7。

| 数据集 | 文件 / 内容 | 项目作用 |
|---|---|---|
| Dataset 1 | `eindhoven_od_matrix.csv` | Eindhoven 起终点出行需求矩阵 |
| Dataset 2 | Shared Mobility Hubs | 共享出行 hub 的位置、容量和经纬度 |
| Dataset 3 | Existing EV Charging Points | 现有 EV 充电点的位置、运营方、连接数和状态 |
| Dataset 5 | Grid Congestion & Constraints | 电网拥堵和容量约束信息 |
| Dataset 6 | Electricity Load (Demand) | Eindhoven 小时级分区电力负荷 |
| Dataset 7 | Electricity Prices | 荷兰小时级批发电价 |

新增 Dataset 3 的原因是：充电调度不能只知道共享出行 hub 在哪里，还需要知道现有充电点在哪里。Dataset 3 可以帮助判断车队是否能在 hub 附近真实充电，以及高需求区域附近是否有足够的充电基础设施。

Dataset 4 仍然不使用，因为 Dataset 5 已经提供了电网拥堵和约束信息。Dataset 4 可以作为未来扩展，用于更细的电网资产位置或容量分析。

## 仓库结构

```text
.
├── README.md
├── README_zh.md
├── scripts/
│   ├── prepare_step3_data.py
│   └── visualize_step3_outputs.py
└── outputs/
    └── step3_preparation/
        ├── cleaned/
        ├── features/
        ├── visualizations/
        ├── data_inventory.md
        └── step3_preparation_report.md
```

原始数据文件夹保留在本地，没有上传到 GitHub。其中一个原始文件超过 GitHub 100 MB 单文件限制，所以仓库中只提交脚本、清洗结果、特征表、报告和可视化图片。

## 如何复现

运行数据准备脚本：

```bash
python scripts/prepare_step3_data.py
```

运行可视化脚本：

```bash
python scripts/visualize_step3_outputs.py
```

脚本主要使用：

- pandas
- numpy
- pathlib
- matplotlib

## 数据准备步骤

准备脚本完成了以下工作：

- 读取 Dataset 1、2、3、5、6、7
- 统一列名格式
- 将可用时间字段解析到小时级别
- 将逗号小数转换为数值字段
- 处理缺失值
- 修正明显不合理的负数
- 从 hub 数据中提取经纬度
- 从 EV 充电点数据中提取经纬度
- 将电价从 `EUR/MWh` 转为 `EUR/kWh`
- 在有意义的地方将 MWh 转为 kWh
- 生成 hub 到最近充电点的可达性指标
- 生成 cleaned CSV、feature CSV、建模准备表、数据清单和准备报告

## 生成的清洗表

清洗后的文件位于：

```text
outputs/step3_preparation/cleaned/
```

| 表名 | 含义 |
|---|---|
| `dataset1_mobility_od_matrix_clean.csv` | 清洗后的 Eindhoven OD 矩阵 |
| `dataset1_mobility_od_long_clean.csv` | 长表格式 OD 数据，包含 origin、destination 和 trip count |
| `dataset2_shared_mobility_hubs_clean.csv` | 清洗后的共享出行 hub 表，包含 station ID、容量和经纬度 |
| `dataset3_existing_ev_charging_points_clean.csv` | 清洗后的现有 EV 充电点表，包含 ID、状态、运营方、连接数、地址和经纬度 |
| `dataset5_congestie_pc6_clean.csv` | postcode 级电网拥堵约束 |
| `dataset5_projecten_clean.csv` | 电网项目和扩容计划信息 |
| `dataset5_tennetcongestie_clean.csv` | TenneT 拥堵区域信息 |
| `dataset5_tennetgebieden_clean.csv` | TenneT 区域容量和排队信息 |
| `dataset5_voedingsgebieden_clean.csv` | feeding-area 级容量、请求和拥堵信息 |
| `dataset6_eindhoven_districts_clean.csv` | Eindhoven district 年度电力需求 |
| `dataset6_eindhoven_zonal_load_clean.csv` | Eindhoven 小时级分区电力负荷 |
| `dataset7_netherlands_hourly_prices_clean.csv` | 荷兰小时级电价，已转换为 `EUR/kWh` |

## 生成的特征表

特征文件位于：

```text
outputs/step3_preparation/features/
```

| 表名 | 含义 |
|---|---|
| `hourly_charging_load.csv` | 基于 OD 需求和城市小时负荷曲线估算的小时级充电负荷 proxy |
| `station_utilization.csv` | hub 容量和位置表；由于缺少充电 session 和占用时间，真实利用率不可计算 |
| `charging_point_locations.csv` | 清洗后的充电点坐标和关键属性 |
| `hub_charging_accessibility.csv` | 每个 hub 到最近充电点的距离，以及 500m、1km、2km 范围内的充电点数量 |
| `zone_demand.csv` | 每个 district 的出行产生量、吸引量和总需求 |
| `solar_surplus.csv` | 太阳能盈余占位表；由于没有太阳能发电数据，不伪造数值 |
| `hourly_price_signal.csv` | 小时级电价和低价窗口标记 |
| `model_ready_hourly_table.csv` | 小时级 zone 建模表，合并电力需求、电价、估算充电负荷和估算充电成本 |

## 报告

| 文件 | 含义 |
|---|---|
| `outputs/step3_preparation/data_inventory.md` | 数据清单，包含文件、行列数、主要字段、用途和限制 |
| `outputs/step3_preparation/step3_preparation_report.md` | 数据准备报告，说明清洗步骤、假设、单位标准化、特征构建和缺失数据问题 |

## 可视化

### 估算小时级充电负荷

该图展示基于 OD 出行需求和城市小时电力负荷曲线生成的充电负荷 proxy。

![Estimated hourly charging load](outputs/step3_preparation/visualizations/hourly_charging_load.png)

### 区域出行需求

该图展示总出行需求最高的 Eindhoven districts。

![Top districts by mobility demand](outputs/step3_preparation/visualizations/zone_demand_top12.png)

### 小时级电价信号

该图展示 2025 年 1 月第一周的荷兰小时级电价，并标出低价窗口。

![Hourly electricity price signal](outputs/step3_preparation/visualizations/hourly_price_signal_jan2025.png)

### 共享出行 hub 位置

该图展示共享出行 hub 的经纬度位置，点大小按 hub 容量缩放。

![Shared mobility hub locations](outputs/step3_preparation/visualizations/shared_mobility_hub_locations.png)

### 现有 EV 充电点位置

该图展示现有 EV 充电点的经纬度位置，点大小按连接数缩放。

![Existing EV charging point locations](outputs/step3_preparation/visualizations/existing_ev_charging_point_locations.png)

### Hub 与现有充电点叠加图

该图将共享出行 hub 和现有 EV 充电点叠加展示，用来观察 hub 是否靠近真实充电基础设施。

![Shared mobility hubs vs existing charging points](outputs/step3_preparation/visualizations/hub_vs_charging_points_map.png)

### 充电点连接数分布

该图展示现有充电点连接数的分布。

![Charging connector count distribution](outputs/step3_preparation/visualizations/charging_connector_count_distribution.png)

### Hub 容量分布

该图展示共享出行 hub 容量分布。

![Station capacity distribution](outputs/step3_preparation/visualizations/station_capacity_distribution.png)

### 建模表小时级摘要

该图比较城市电力需求和估算充电负荷 proxy 的小时级变化。

![Model ready hourly summary](outputs/step3_preparation/visualizations/model_ready_hourly_summary.png)

## 重要限制

当前选用数据仍然不包含：

- 真实 EV 充电 session
- 车辆 SOC
- 车辆 ID 或车队规模
- 充电桩功率
- 站点实时占用时间
- 太阳能发电数据

因此：

- `hourly_charging_load.csv` 是估算 proxy，不是真实观测的 EV 充电负荷
- `station_utilization.csv` 无法给出真实利用率
- `solar_surplus.csv` 无法给出真实太阳能盈余
- Dataset 3 支持充电点位置和连接数分析，但不支持实时占用或单车级充电决策

这些限制被明确记录，而不是用伪造数据填补。

## 后续建议补充的数据

如果要从数据准备进入真实充电优化模型，建议补充：

- 车辆 SOC、电池容量、当前位置和下一次可用时间
- 真实充电 session，包括开始时间、结束时间、站点 ID、充电量和充电功率
- 站点基础设施数据，例如 charger count、plug type 和最大功率
- 运营约束，例如最低 SOC 和订单需求
- 分布式能源数据，例如太阳能发电、储能状态或本地电网容量
