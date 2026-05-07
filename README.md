# MD-CBL: 城市共享电动车充电调度数据准备

本项目面向城市共享出行 / 租赁电动车队运营商，目标是为一个数据驱动的 EV 充电调度工具准备建模数据。这个工具未来可以帮助运营方回答：

- 哪些车应该优先充电？
- 什么时候充电更便宜？
- 应该在哪些共享出行 hub 或区域安排充电？
- 如何在保持车辆可用性的同时，减少充电成本和充电拥堵？

当前仓库完成的是 Step 3: Data Selection & Preparation，也就是数据选择、清洗、特征构建和初步可视化。

## 数据选择

本项目只使用以下 5 个数据集：

| 数据集 | 文件 / 内容 | 作用 |
|---|---|---|
| Dataset 1 | `eindhoven_od_matrix.csv` | Eindhoven 区域间出行需求 OD 矩阵，用来判断哪些区域产生和吸引更多出行需求 |
| Dataset 2 | Shared Mobility Hubs | 共享出行 hub 的位置、容量和经纬度，用来表示潜在车辆停放 / 充电位置 |
| Dataset 5 | Grid Congestion & Constraints | 电网拥堵、输电容量和区域约束，用来识别充电调度中的电网风险 |
| Dataset 6 | Electricity Load (Demand) | Eindhoven 分区小时级电力负荷，用来构建小时级需求背景 |
| Dataset 7 | Electricity Prices | 荷兰小时级批发电价，用来识别低价充电窗口 |

没有使用 Dataset 3 和 Dataset 4 参与建模准备，因为当前任务明确限定只使用 Dataset 1、2、5、6、7。

## 处理流程

主要脚本：

```bash
python scripts/prepare_step3_data.py
python scripts/visualize_step3_outputs.py
```

处理内容包括：

- 统一列名格式
- 解析时间字段到小时级别
- 清洗缺失值和明显错误值
- 将电价从 `EUR/MWh` 转换为 `EUR/kWh`
- 将能量单位统一到 `kWh`
- 从 hub 数据中提取经纬度
- 构建小时级特征表
- 生成 README 可视化图表

## 生成的数据表

所有输出文件都位于：

```text
outputs/step3_preparation/
```

### 清洗后的数据表

| 输出表 | 含义 |
|---|---|
| `cleaned/dataset1_mobility_od_matrix_clean.csv` | 清洗后的原始 OD 矩阵 |
| `cleaned/dataset1_mobility_od_long_clean.csv` | 长表格式 OD 数据：origin、destination、trip_count |
| `cleaned/dataset2_shared_mobility_hubs_clean.csv` | 清洗后的共享出行 hub 表，包含 station_id、容量、经纬度 |
| `cleaned/dataset5_congestie_pc6_clean.csv` | postcode 级电网拥堵约束 |
| `cleaned/dataset5_projecten_clean.csv` | 电网项目和扩容计划 |
| `cleaned/dataset5_tennetcongestie_clean.csv` | TenneT 电网拥堵区域信息 |
| `cleaned/dataset5_tennetgebieden_clean.csv` | TenneT 区域容量与请求信息 |
| `cleaned/dataset5_voedingsgebieden_clean.csv` | feeding area 级容量、请求和拥堵信息 |
| `cleaned/dataset6_eindhoven_districts_clean.csv` | Eindhoven district 年度电力需求 |
| `cleaned/dataset6_eindhoven_zonal_load_clean.csv` | Eindhoven zone 小时级电力负荷 |
| `cleaned/dataset7_netherlands_hourly_prices_clean.csv` | 荷兰小时级电价，已转换为 EUR/kWh |

### 特征表

| 输出表 | 含义 |
|---|---|
| `features/hourly_charging_load.csv` | 估算的每小时充电负载。由于没有真实充电记录，该表用 OD 总需求和城市小时负荷曲线构建 proxy |
| `features/station_utilization.csv` | 站点利用率表。因为缺少真实充电 session / 占用时间，真实 utilization_rate 留空并说明原因 |
| `features/zone_demand.csv` | 每个 district 的 trip productions、trip attractions 和总需求 |
| `features/solar_surplus.csv` | 太阳能盈余表。由于选定数据集中没有太阳能发电量，因此不伪造数值，只标记无法计算 |
| `features/hourly_price_signal.csv` | 小时级电价信号和低价窗口标记 |
| `features/model_ready_hourly_table.csv` | 建模准备表，合并小时、zone、电力负荷、电价、估算充电负载和成本 |

### 报告文件

| 文件 | 含义 |
|---|---|
| `data_inventory.md` | 数据清单：每个数据集的文件、行列数、主要字段、用途和限制 |
| `step3_preparation_report.md` | 数据准备报告：清洗步骤、单位标准化、时间粒度、空间对齐、生成文件和假设 |

## 可视化结果

### 估算每小时充电负载

该图展示根据 OD 出行需求和城市小时负荷曲线估算出的 charging load proxy。

![Estimated hourly charging load](outputs/step3_preparation/visualizations/hourly_charging_load.png)

### 区域出行需求

该图展示总出行需求最高的 Eindhoven districts。

![Top districts by mobility demand](outputs/step3_preparation/visualizations/zone_demand_top12.png)

### 荷兰小时级电价信号

该图展示 2025 年 1 月第一周的小时级电价，并标出低价窗口。

![Hourly electricity price signal](outputs/step3_preparation/visualizations/hourly_price_signal_jan2025.png)

### 共享出行 hub 空间分布

该图展示共享出行 hub 的经纬度位置，点大小按 hub 容量放大。

![Shared mobility hub locations](outputs/step3_preparation/visualizations/shared_mobility_hub_locations.png)

### 共享出行 hub 容量分布

该图展示 hub 容量的分布情况。

![Station capacity distribution](outputs/step3_preparation/visualizations/station_capacity_distribution.png)

### 建模表小时级摘要

该图展示城市总电力负荷和估算充电负荷 proxy 的小时级变化。

![Model ready hourly summary](outputs/step3_preparation/visualizations/model_ready_hourly_summary.png)

## 关键限制

当前选定数据集中没有以下信息：

- 真实 EV 充电 session
- 车辆 SOC
- 车辆 ID / fleet size
- 充电桩功率和插头数量
- 真实站点占用时间
- 太阳能发电量

因此，`hourly_charging_load.csv` 是估算 proxy，不是真实观测充电负载；`station_utilization.csv` 和 `solar_surplus.csv` 明确标记了无法真实计算的原因。

## 下一步

后续如果要进入调度模型阶段，建议补充：

- EV 车辆状态数据：SOC、电池容量、当前位置、可用时间
- 真实充电 session：开始时间、结束时间、站点、充电量、功率
- 站点基础设施：charger count、plug type、最大功率
- 运营约束：车辆最晚可用时间、服务需求、最低 SOC
- 分布式能源数据：太阳能发电、储能状态或本地电网容量
