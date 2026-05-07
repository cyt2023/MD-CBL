# Step 3 Preparation Report

## Selected datasets
Datasets selected: 1, 2, 3, 5, 6, and 7.

These datasets support a proxy-based charging decision environment by combining mobility demand, shared mobility hub locations, existing EV charging infrastructure, grid congestion constraints, electricity load, and Dutch hourly electricity prices.

## Cleaning performed
- Standardized column names to lower snake case.
- Parsed timestamps to hourly `timestamp_hour` where timestamps were available.
- Converted numeric fields with decimal commas to numeric values.
- Clipped impossible negative demand, capacity, and trip-count values to zero.
- Extracted hub latitude and longitude from `geo_point_2d`.
- Extracted existing EV charging point latitude and longitude from `geo_point_2d`.
- Standardized charging point IDs, operator, status, address, connector count, and parking-space type where available.
- Kept raw files untouched and wrote all prepared files under `outputs/step3_preparation/`.

## Unit standardization
- Power: `demand_mw` retained as MW; charging feature expressed as kWh per hour.
- Energy: MWh fields converted to kWh where useful.
- Prices: `Price (EUR/MWhe)` converted to `electricity_price_eur_per_kwh` by dividing by 1000.

## Time resolution
Hourly resolution was used for the load, price, estimated charging-load proxy, and modelling-ready table.

## Spatial alignment
Hub and existing charging point coordinates were standardized to latitude/longitude. OD demand uses Eindhoven district IDs. Electricity load uses zone IDs. No reliable district-to-zone mapping file is present in the selected datasets, so district-to-zone spatial joins were not forced.

## Features created
- `hourly_charging_load.csv`: estimated hourly charging demand proxy based on OD trip demand allocated over the observed hourly electricity load profile.
- `station_utilization.csv`: hub capacity/location table with utilization marked unavailable because selected datasets contain no sessions or occupied-time data.
- `charging_point_locations.csv`: cleaned existing EV charging point locations and key attributes.
- `hub_charging_accessibility.csv`: nearest charging point distance and counts of charging points within 500 m, 1 km, and 2 km of each shared mobility hub.
- `zone_demand.csv`: trip productions, attractions, and total demand per district from the OD matrix.
- `solar_surplus.csv`: created with missing solar fields and a status column because no solar generation data exists in the selected datasets.
- `hourly_price_signal.csv`: Dutch hourly electricity price and low-price-window flag.
- `model_ready_hourly_table.csv`: hourly zone load joined with price and the estimated charging-load proxy.

## Assumptions
- Estimated charging load uses 7.0 kWh per OD trip and distributes total trip energy over the hourly city electricity load profile.
- Dutch hourly price data was used because the project geography is Eindhoven / Netherlands.
- Dataset 3 charging point `aansluitingen` is treated as connector count, not charger power.
- Dataset 4 is not used because Dataset 5 already provides grid congestion and constraint information; Dataset 4 can be treated as a future extension if detailed grid asset geometry is needed.
- The selected datasets do not include actual EV charging sessions, charger occupancy, vehicle state of charge, vehicle IDs, fleet size, or solar generation.

## Problems or missing columns
- Actual charging load cannot be observed from selected datasets.
- Station utilization cannot be calculated as a real utilization rate without session, occupancy, or vehicle dwell-time data.
- Solar surplus cannot be calculated without solar generation.
- Dataset 3 provides charging point locations and connector counts, but no real-time charger occupation, session history, or charger power ratings.
- Dataset 5 congestion files are useful constraints but do not directly map to the Eindhoven hub coordinates without an additional postcode/grid-area spatial join.

## Generated files
- `outputs/step3_preparation/cleaned/dataset1_mobility_od_long_clean.csv`
- `outputs/step3_preparation/cleaned/dataset1_mobility_od_matrix_clean.csv`
- `outputs/step3_preparation/cleaned/dataset2_shared_mobility_hubs_clean.csv`
- `outputs/step3_preparation/cleaned/dataset3_existing_ev_charging_points_clean.csv`
- `outputs/step3_preparation/cleaned/dataset5_congestie_pc6_clean.csv`
- `outputs/step3_preparation/cleaned/dataset5_projecten_clean.csv`
- `outputs/step3_preparation/cleaned/dataset5_tennetcongestie_clean.csv`
- `outputs/step3_preparation/cleaned/dataset5_tennetgebieden_clean.csv`
- `outputs/step3_preparation/cleaned/dataset5_voedingsgebieden_clean.csv`
- `outputs/step3_preparation/cleaned/dataset6_eindhoven_districts_clean.csv`
- `outputs/step3_preparation/cleaned/dataset6_eindhoven_zonal_load_clean.csv`
- `outputs/step3_preparation/cleaned/dataset7_netherlands_hourly_prices_clean.csv`
- `outputs/step3_preparation/data_inventory.md`
- `outputs/step3_preparation/features/charging_point_locations.csv`
- `outputs/step3_preparation/features/hourly_charging_load.csv`
- `outputs/step3_preparation/features/hourly_price_signal.csv`
- `outputs/step3_preparation/features/hub_charging_accessibility.csv`
- `outputs/step3_preparation/features/model_ready_hourly_table.csv`
- `outputs/step3_preparation/features/solar_surplus.csv`
- `outputs/step3_preparation/features/station_utilization.csv`
- `outputs/step3_preparation/features/zone_demand.csv`
- `outputs/step3_preparation/step3_preparation_report.md`
- `outputs/step3_preparation/visualizations/charging_connector_count_distribution.png`
- `outputs/step3_preparation/visualizations/existing_ev_charging_point_locations.png`
- `outputs/step3_preparation/visualizations/hourly_charging_load.png`
- `outputs/step3_preparation/visualizations/hourly_price_signal_jan2025.png`
- `outputs/step3_preparation/visualizations/hub_vs_charging_points_map.png`
- `outputs/step3_preparation/visualizations/model_ready_hourly_summary.png`
- `outputs/step3_preparation/visualizations/shared_mobility_hub_locations.png`
- `outputs/step3_preparation/visualizations/station_capacity_distribution.png`
- `outputs/step3_preparation/visualizations/zone_demand_top12.png`