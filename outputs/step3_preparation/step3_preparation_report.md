# Step 3 Preparation Report

## Selected datasets
Datasets selected: 1, 2, 5, 6, and 7.

These datasets support the scheduler concept by combining mobility demand, shared mobility hub locations, grid congestion constraints, electricity load, and Dutch hourly electricity prices.

## Cleaning performed
- Standardized column names to lower snake case.
- Parsed timestamps to hourly `timestamp_hour` where timestamps were available.
- Converted numeric fields with decimal commas to numeric values.
- Clipped impossible negative demand, capacity, and trip-count values to zero.
- Extracted hub latitude and longitude from `geo_point_2d`.
- Kept raw files untouched and wrote all prepared files under `outputs/step3_preparation/`.

## Unit standardization
- Power: `demand_mw` retained as MW; charging feature expressed as kWh per hour.
- Energy: MWh fields converted to kWh where useful.
- Prices: `Price (EUR/MWhe)` converted to `electricity_price_eur_per_kwh` by dividing by 1000.

## Time resolution
Hourly resolution was used for the load, price, estimated charging-load proxy, and modelling-ready table.

## Spatial alignment
Hub coordinates were standardized to latitude/longitude. OD demand uses Eindhoven district IDs. Electricity load uses zone IDs. No reliable district-to-zone or hub-to-district mapping file is present in the selected datasets, so spatial joins were not forced.

## Features created
- `hourly_charging_load.csv`: estimated hourly charging demand proxy based on OD trip demand allocated over the observed hourly electricity load profile.
- `station_utilization.csv`: hub capacity/location table with utilization marked unavailable because selected datasets contain no sessions or occupied-time data.
- `zone_demand.csv`: trip productions, attractions, and total demand per district from the OD matrix.
- `solar_surplus.csv`: created with missing solar fields and a status column because no solar generation data exists in the selected datasets.
- `hourly_price_signal.csv`: Dutch hourly electricity price and low-price-window flag.
- `model_ready_hourly_table.csv`: hourly zone load joined with price and the estimated charging-load proxy.

## Assumptions
- Estimated charging load uses 7.0 kWh per OD trip and distributes total trip energy over the hourly city electricity load profile.
- Dutch hourly price data was used because the project geography is Eindhoven / Netherlands.
- The selected datasets do not include actual EV charging sessions, charger occupancy, vehicle state of charge, fleet size, or solar generation.

## Problems or missing columns
- Actual charging load cannot be observed from selected datasets.
- Station utilization cannot be calculated as a real utilization rate without session, occupancy, or vehicle dwell-time data.
- Solar surplus cannot be calculated without solar generation.
- Dataset 5 congestion files are useful constraints but do not directly map to the Eindhoven hub coordinates without an additional postcode/grid-area spatial join.

## Generated files
- `outputs/step3_preparation/cleaned/dataset1_mobility_od_long_clean.csv`
- `outputs/step3_preparation/cleaned/dataset1_mobility_od_matrix_clean.csv`
- `outputs/step3_preparation/cleaned/dataset2_shared_mobility_hubs_clean.csv`
- `outputs/step3_preparation/cleaned/dataset5_congestie_pc6_clean.csv`
- `outputs/step3_preparation/cleaned/dataset5_projecten_clean.csv`
- `outputs/step3_preparation/cleaned/dataset5_tennetcongestie_clean.csv`
- `outputs/step3_preparation/cleaned/dataset5_tennetgebieden_clean.csv`
- `outputs/step3_preparation/cleaned/dataset5_voedingsgebieden_clean.csv`
- `outputs/step3_preparation/cleaned/dataset6_eindhoven_districts_clean.csv`
- `outputs/step3_preparation/cleaned/dataset6_eindhoven_zonal_load_clean.csv`
- `outputs/step3_preparation/cleaned/dataset7_netherlands_hourly_prices_clean.csv`
- `outputs/step3_preparation/data_inventory.md`
- `outputs/step3_preparation/features/hourly_charging_load.csv`
- `outputs/step3_preparation/features/hourly_price_signal.csv`
- `outputs/step3_preparation/features/model_ready_hourly_table.csv`
- `outputs/step3_preparation/features/solar_surplus.csv`
- `outputs/step3_preparation/features/station_utilization.csv`
- `outputs/step3_preparation/features/zone_demand.csv`
- `outputs/step3_preparation/step3_preparation_report.md`