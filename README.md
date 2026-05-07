# MD-CBL: Urban E-Mobility Charging Scheduler Data Preparation

[Chinese README / 中文说明](README_zh.md)

This repository contains the Step 3 data selection and preparation work for an urban e-mobility startup project. The project goal is to prepare modelling data for a data-driven charging scheduler for shared mobility and rental EV fleet operators.

The future scheduler should help operators decide:

- which EVs should charge first
- when charging should happen
- where vehicles should charge
- how long charging should last
- how to maintain vehicle availability while reducing electricity cost and charger congestion

This repository currently focuses on data preparation, feature creation, reporting, and visualization. It does not yet implement the final optimization scheduler.

## Selected Datasets

Only datasets 1, 2, 5, 6, and 7 are used in this project.

| Dataset | Source file or content | Role in the project |
|---|---|---|
| Dataset 1 | `eindhoven_od_matrix.csv` | Eindhoven origin-destination mobility demand matrix |
| Dataset 2 | Shared Mobility Hubs | Shared mobility hub locations, capacities, and coordinates |
| Dataset 5 | Grid Congestion & Constraints | Grid congestion and capacity constraint indicators |
| Dataset 6 | Electricity Load (Demand) | Eindhoven hourly zonal electricity demand |
| Dataset 7 | Electricity Prices | Netherlands hourly wholesale electricity prices |

Datasets 3 and 4 are not used in the Step 3 preparation because the project scope was limited to datasets 1, 2, 5, 6, and 7.

## Repository Structure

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

Raw dataset folders are kept locally and are not committed to GitHub. One raw file is larger than GitHub's 100 MB file limit, so the repository includes the preparation scripts, cleaned outputs, feature tables, reports, and visualizations.

## How To Reproduce

Run the data preparation script:

```bash
python scripts/prepare_step3_data.py
```

Run the visualization script:

```bash
python scripts/visualize_step3_outputs.py
```

The scripts use:

- pandas
- numpy
- pathlib
- matplotlib

## Data Preparation Steps

The preparation script performs the following work:

- loads datasets 1, 2, 5, 6, and 7
- standardizes column names
- parses timestamps to hourly resolution where available
- converts decimal-comma numeric values to numeric columns
- handles missing values
- clips obvious impossible negative values
- extracts latitude and longitude from hub location data
- converts electricity prices from `EUR/MWh` to `EUR/kWh`
- converts MWh fields to kWh where useful
- creates cleaned CSV files
- creates feature CSV files
- creates a modelling-ready hourly table
- writes a data inventory and preparation report

## Generated Cleaned Tables

Cleaned files are saved in:

```text
outputs/step3_preparation/cleaned/
```

| Table | Description |
|---|---|
| `dataset1_mobility_od_matrix_clean.csv` | Cleaned Eindhoven OD matrix |
| `dataset1_mobility_od_long_clean.csv` | Long-format OD table with origin, destination, and trip count |
| `dataset2_shared_mobility_hubs_clean.csv` | Cleaned shared mobility hub table with station ID, capacity, and coordinates |
| `dataset5_congestie_pc6_clean.csv` | Postcode-level grid congestion constraints |
| `dataset5_projecten_clean.csv` | Grid project and expansion planning information |
| `dataset5_tennetcongestie_clean.csv` | TenneT congestion area information |
| `dataset5_tennetgebieden_clean.csv` | TenneT area capacity and queue information |
| `dataset5_voedingsgebieden_clean.csv` | Feeding-area capacity, request, and congestion information |
| `dataset6_eindhoven_districts_clean.csv` | Eindhoven district annual electricity demand |
| `dataset6_eindhoven_zonal_load_clean.csv` | Eindhoven hourly zonal electricity demand |
| `dataset7_netherlands_hourly_prices_clean.csv` | Netherlands hourly electricity prices converted to `EUR/kWh` |

## Generated Feature Tables

Feature files are saved in:

```text
outputs/step3_preparation/features/
```

| Table | Description |
|---|---|
| `hourly_charging_load.csv` | Estimated hourly charging-load proxy based on OD demand and the city hourly load profile |
| `station_utilization.csv` | Hub capacity and location table with utilization marked unavailable because no charging-session or occupied-time data exists |
| `zone_demand.csv` | Trip productions, trip attractions, and total demand by district |
| `solar_surplus.csv` | Solar surplus placeholder with a clear status column because no solar generation data exists in the selected datasets |
| `hourly_price_signal.csv` | Hourly Netherlands electricity price and low-price-window flag |
| `model_ready_hourly_table.csv` | Hourly zone-level modelling table combining electricity demand, electricity price, estimated charging load, and estimated charging cost |

## Reports

| File | Description |
|---|---|
| `outputs/step3_preparation/data_inventory.md` | Data inventory with files, row and column counts, main fields, usefulness, and limitations |
| `outputs/step3_preparation/step3_preparation_report.md` | Preparation report describing cleaning steps, assumptions, unit standardization, feature creation, and missing data issues |

## Visualizations

### Estimated Hourly Charging Load

This figure shows the estimated charging-load proxy created from OD trip demand and the observed hourly electricity load profile.

![Estimated hourly charging load](outputs/step3_preparation/visualizations/hourly_charging_load.png)

### District Mobility Demand

This figure shows the Eindhoven districts with the highest total mobility demand.

![Top districts by mobility demand](outputs/step3_preparation/visualizations/zone_demand_top12.png)

### Hourly Electricity Price Signal

This figure shows the Netherlands hourly electricity price signal for the first week of January 2025, with low-price windows highlighted.

![Hourly electricity price signal](outputs/step3_preparation/visualizations/hourly_price_signal_jan2025.png)

### Shared Mobility Hub Locations

This figure shows shared mobility hub coordinates. Point size is scaled by total hub capacity.

![Shared mobility hub locations](outputs/step3_preparation/visualizations/shared_mobility_hub_locations.png)

### Hub Capacity Distribution

This figure shows the distribution of shared mobility hub capacities.

![Station capacity distribution](outputs/step3_preparation/visualizations/station_capacity_distribution.png)

### Model-Ready Hourly Summary

This figure compares city electricity demand and the estimated charging-load proxy over time.

![Model ready hourly summary](outputs/step3_preparation/visualizations/model_ready_hourly_summary.png)

## Important Limitations

The selected datasets do not contain:

- real EV charging sessions
- vehicle state of charge
- vehicle IDs or fleet size
- charger power ratings
- plug counts
- station occupied time
- solar generation data

Because of these gaps:

- `hourly_charging_load.csv` is an estimated proxy, not an observed EV charging load table
- `station_utilization.csv` cannot contain a real utilization rate
- `solar_surplus.csv` cannot contain real solar surplus values

These limitations are documented explicitly instead of being filled with fabricated values.

## Suggested Next Data Additions

To move from data preparation to a real charging optimization model, the project should add:

- vehicle SOC, battery capacity, current location, and next required availability time
- real charging sessions with start time, end time, station ID, charged energy, and charging power
- station infrastructure data such as charger count, plug type, and maximum power
- operational constraints such as minimum SOC and booking demand
- distributed energy data such as solar generation, storage status, or local grid capacity
