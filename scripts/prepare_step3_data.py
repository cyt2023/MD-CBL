from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "outputs" / "step3_preparation"
CLEAN_DIR = OUTPUT_DIR / "cleaned"
FEATURE_DIR = OUTPUT_DIR / "features"

ASSUMED_KWH_PER_TRIP = 7.0
EARTH_RADIUS_KM = 6371.0


def find_dataset_dir(number: int) -> Path:
    matches = [p for p in ROOT.iterdir() if p.is_dir() and p.name.startswith(f"Dataset {number}")]
    if not matches:
        raise FileNotFoundError(f"Could not find Dataset {number} folder")
    return matches[0]


def clean_column_names(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [
        str(col).replace("\ufeff", "").strip().lower().replace(" ", "_")
        for col in df.columns
    ]
    return df


def read_csv_auto(path: Path) -> pd.DataFrame:
    print(f"Loading CSV: {path}")
    df = pd.read_csv(path, sep=None, engine="python", encoding="utf-8-sig")
    print(f"  columns: {list(df.columns)}")
    return clean_column_names(df)


def to_number(series: pd.Series) -> pd.Series:
    return pd.to_numeric(
        series.astype(str)
        .str.strip()
        .str.replace(",", ".", regex=False)
        .replace({"": np.nan, "nan": np.nan, "None": np.nan}),
        errors="coerce",
    )


def parse_hour(series: pd.Series) -> pd.Series:
    parsed = pd.to_datetime(series, errors="coerce")
    return parsed.dt.floor("h")


def parse_datetime(series: pd.Series) -> pd.Series:
    parsed = pd.to_datetime(series, errors="coerce", utc=True)
    return parsed.dt.tz_localize(None)


def split_geo_point(value):
    if pd.isna(value):
        return pd.Series({"latitude": np.nan, "longitude": np.nan})
    parts = [x.strip() for x in str(value).split(",")]
    if len(parts) < 2:
        return pd.Series({"latitude": np.nan, "longitude": np.nan})
    return pd.Series(
        {"latitude": pd.to_numeric(parts[0], errors="coerce"),
         "longitude": pd.to_numeric(parts[1], errors="coerce")}
    )


def first_existing_column(df: pd.DataFrame, candidates: list[str]):
    for col in candidates:
        if col in df.columns:
            return col
    return None


def haversine_km(lat1, lon1, lat2, lon2):
    lat1 = np.radians(lat1)
    lon1 = np.radians(lon1)
    lat2 = np.radians(lat2)
    lon2 = np.radians(lon2)
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = np.sin(dlat / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2) ** 2
    return 2 * EARTH_RADIUS_KM * np.arcsin(np.sqrt(a))


def save_csv(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    print(f"Saved {path.relative_to(ROOT)} rows={len(df)} cols={len(df.columns)}")


def load_and_clean_dataset_1():
    d1 = find_dataset_dir(1)
    path = d1 / "eindhoven_od_matrix.csv"
    od = read_csv_auto(path)
    destination_cols = [c for c in od.columns if c != "origin_district"]
    for col in destination_cols:
        od[col] = to_number(od[col]).fillna(0).clip(lower=0)

    od_long = od.melt(
        id_vars="origin_district",
        var_name="destination_district",
        value_name="trip_count",
    )
    od_long["origin_district"] = od_long["origin_district"].astype(str).str.strip().str.upper()
    od_long["destination_district"] = od_long["destination_district"].astype(str).str.strip().str.upper()
    od_long["trip_count"] = to_number(od_long["trip_count"]).fillna(0).clip(lower=0)
    od_long = od_long[od_long["trip_count"] > 0].copy()

    save_csv(od, CLEAN_DIR / "dataset1_mobility_od_matrix_clean.csv")
    save_csv(od_long, CLEAN_DIR / "dataset1_mobility_od_long_clean.csv")
    return path, od, od_long


def load_and_clean_dataset_2():
    d2 = find_dataset_dir(2)
    path = d2 / "Locaties Deelmobiliteit Hubs (punt)" / "locaties-deelmobiliteit-hubs-punt.csv"
    hubs = read_csv_auto(path)

    hubs["station_id"] = [f"HUB_{i:03d}" for i in range(1, len(hubs) + 1)]
    for col in [
        "capaciteit_auto",
        "capaciteit_scooter",
        "capaciteit_bakfiets",
        "capaciteit_fiets",
        "capaciteit_mix",
    ]:
        if col in hubs.columns:
            hubs[col] = to_number(hubs[col]).fillna(0).clip(lower=0)

    if "geo_point_2d" in hubs.columns:
        hubs = pd.concat([hubs, hubs["geo_point_2d"].apply(split_geo_point)], axis=1)

    capacity_cols = [c for c in hubs.columns if c.startswith("capaciteit_")]
    hubs["total_capacity"] = hubs[capacity_cols].sum(axis=1) if capacity_cols else np.nan
    save_csv(hubs, CLEAN_DIR / "dataset2_shared_mobility_hubs_clean.csv")
    return path, hubs


def load_and_clean_dataset_3():
    d3 = find_dataset_dir(3)
    path = d3 / "oplaadpalen.csv"
    charging = read_csv_auto(path)

    id_col = first_existing_column(charging, ["geovisia_id", "id", "objectid"])
    numeric_id_col = first_existing_column(charging, ["id", "objectid"])
    operator_col = first_existing_column(charging, ["aanbieder", "operator", "provider"])
    connector_col = first_existing_column(charging, ["aansluitingen", "connectors", "connector_count"])
    address_col = first_existing_column(charging, ["adres", "address"])
    status_col = first_existing_column(charging, ["status", "availability_status"])
    parking_type_col = first_existing_column(charging, ["type_parkeerplaats", "parking_type"])
    placement_col = first_existing_column(charging, ["datumplaatsing", "placement_date"])

    if "geo_point_2d" in charging.columns:
        charging = pd.concat([charging, charging["geo_point_2d"].apply(split_geo_point)], axis=1)

    cleaned = pd.DataFrame()
    cleaned["charging_point_id"] = (
        charging[id_col].astype(str).str.strip()
        if id_col
        else [f"CP_{i:04d}" for i in range(1, len(charging) + 1)]
    )
    cleaned["source_numeric_id"] = to_number(charging[numeric_id_col]) if numeric_id_col else np.nan
    cleaned["status"] = charging[status_col].astype(str).str.strip() if status_col else np.nan
    cleaned["operator"] = charging[operator_col].astype(str).str.strip() if operator_col else np.nan
    cleaned["connector_count"] = (
        to_number(charging[connector_col]).clip(lower=0) if connector_col else np.nan
    )
    cleaned["address"] = charging[address_col].astype(str).str.strip() if address_col else np.nan
    cleaned["parking_space_type"] = (
        charging[parking_type_col].astype(str).str.strip() if parking_type_col else np.nan
    )
    cleaned["placement_date"] = (
        parse_datetime(charging[placement_col]) if placement_col else pd.NaT
    )
    cleaned["latitude"] = to_number(charging["latitude"]) if "latitude" in charging.columns else np.nan
    cleaned["longitude"] = to_number(charging["longitude"]) if "longitude" in charging.columns else np.nan

    for optional_col in ["linkerparkeervak", "rechterparkeervak"]:
        if optional_col in charging.columns:
            cleaned[optional_col] = charging[optional_col].astype(str).str.strip()

    cleaned = cleaned.drop_duplicates(subset=["charging_point_id"]).copy()
    cleaned = cleaned.sort_values("charging_point_id")
    save_csv(cleaned, CLEAN_DIR / "dataset3_existing_ev_charging_points_clean.csv")
    return path, cleaned


def load_and_clean_dataset_5():
    d5 = find_dataset_dir(5)
    files = [
        "congestie_pc6.csv",
        "projecten.csv",
        "tennetcongestie.csv",
        "tennetgebieden.csv",
        "voedingsgebieden.csv",
    ]
    cleaned = {}
    for name in files:
        path = d5 / name
        df = read_csv_auto(path)
        for col in df.columns:
            if any(key in col for key in ["capaciteit", "verzoeken", "wachtrij", "afname", "opwek", "jaar", "kwartaal"]):
                converted = to_number(df[col])
                if converted.notna().sum() > 0:
                    df[col] = converted
        for date_col in ["start", "eind"]:
            if date_col in df.columns:
                df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
        save_csv(df, CLEAN_DIR / f"dataset5_{Path(name).stem}_clean.csv")
        cleaned[name] = (path, df)
    return cleaned


def load_and_clean_dataset_6():
    d6 = find_dataset_dir(6)
    load_path = d6 / "eindhoven_zonal_load.csv"
    districts_path = d6 / "eindhoven_districts.csv"

    zonal = read_csv_auto(load_path)
    zonal["timestamp_hour"] = parse_hour(zonal["timestamp"])
    zonal["zone_id"] = zonal["zone_id"].astype(str).str.strip()
    zonal["demand_mw"] = to_number(zonal["demand_mw"]).clip(lower=0)
    zonal = zonal.dropna(subset=["timestamp_hour", "zone_id", "demand_mw"]).copy()
    zonal["demand_kwh"] = zonal["demand_mw"] * 1000.0

    districts = read_csv_auto(districts_path)
    districts["annual_mwh"] = to_number(districts["annual_mwh"]).clip(lower=0)
    districts["annual_kwh"] = districts["annual_mwh"] * 1000.0

    save_csv(zonal, CLEAN_DIR / "dataset6_eindhoven_zonal_load_clean.csv")
    save_csv(districts, CLEAN_DIR / "dataset6_eindhoven_districts_clean.csv")
    return load_path, zonal, districts_path, districts


def load_and_clean_dataset_7():
    d7 = find_dataset_dir(7)
    path = d7 / "european_wholesale_electricity_price_data_hourly" / "Netherlands.csv"
    prices = read_csv_auto(path)
    prices["timestamp_hour"] = parse_hour(prices["datetime_(local)"])
    prices["electricity_price_eur_per_mwh"] = to_number(prices["price_(eur/mwhe)"])
    prices["electricity_price_eur_per_kwh"] = prices["electricity_price_eur_per_mwh"] / 1000.0
    prices = prices.dropna(subset=["timestamp_hour", "electricity_price_eur_per_kwh"]).copy()
    prices = prices.sort_values("timestamp_hour")
    save_csv(prices, CLEAN_DIR / "dataset7_netherlands_hourly_prices_clean.csv")
    return path, prices


def create_features(od_long, hubs, charging_points, zonal_load, prices):
    city_hourly_load = (
        zonal_load.groupby("timestamp_hour", as_index=False)
        .agg(city_electricity_demand_kwh=("demand_kwh", "sum"))
        .sort_values("timestamp_hour")
    )

    total_weekly_trips = od_long["trip_count"].sum()
    total_estimated_ev_energy_kwh = total_weekly_trips * ASSUMED_KWH_PER_TRIP
    city_hourly_load["load_profile_share"] = (
        city_hourly_load["city_electricity_demand_kwh"]
        / city_hourly_load["city_electricity_demand_kwh"].sum()
    )
    hourly_charging = city_hourly_load[["timestamp_hour", "load_profile_share"]].copy()
    hourly_charging["estimated_charging_load_kwh"] = (
        hourly_charging["load_profile_share"] * total_estimated_ev_energy_kwh
    )
    hourly_charging["is_observed_charging_load"] = False
    hourly_charging["method"] = (
        "Proxy: OD trip demand allocated over observed hourly electricity load profile; "
        f"assumes {ASSUMED_KWH_PER_TRIP} kWh per trip."
    )
    save_csv(hourly_charging, FEATURE_DIR / "hourly_charging_load.csv")

    station_util = hubs[
        ["station_id", "naam", "zone_type", "latitude", "longitude", "total_capacity"]
    ].copy()
    station_util["utilization_rate"] = np.nan
    station_util["calculation_status"] = (
        "Not directly calculable: selected datasets contain hub capacity/location but no "
        "charging sessions, vehicle occupancy, or occupied-time observations."
    )
    save_csv(station_util, FEATURE_DIR / "station_utilization.csv")

    charging_locations_cols = [
        "charging_point_id",
        "status",
        "operator",
        "connector_count",
        "address",
        "parking_space_type",
        "latitude",
        "longitude",
    ]
    charging_locations = charging_points[
        [col for col in charging_locations_cols if col in charging_points.columns]
    ].copy()
    save_csv(charging_locations, FEATURE_DIR / "charging_point_locations.csv")

    hub_charging_accessibility = create_hub_charging_accessibility(hubs, charging_points)
    save_csv(hub_charging_accessibility, FEATURE_DIR / "hub_charging_accessibility.csv")

    origin = od_long.groupby("origin_district", as_index=False).agg(
        trip_productions=("trip_count", "sum")
    ).rename(columns={"origin_district": "district_id"})
    dest = od_long.groupby("destination_district", as_index=False).agg(
        trip_attractions=("trip_count", "sum")
    ).rename(columns={"destination_district": "district_id"})
    zone_demand = origin.merge(dest, on="district_id", how="outer")
    zone_demand[["trip_productions", "trip_attractions"]] = zone_demand[
        ["trip_productions", "trip_attractions"]
    ].fillna(0)
    zone_demand["total_trip_demand"] = (
        zone_demand["trip_productions"] + zone_demand["trip_attractions"]
    )
    zone_demand = zone_demand.sort_values("district_id")
    save_csv(zone_demand, FEATURE_DIR / "zone_demand.csv")

    solar_surplus = pd.DataFrame(
        {
            "timestamp_hour": city_hourly_load["timestamp_hour"],
            "solar_generation_kwh": np.nan,
            "estimated_charging_load_kwh": hourly_charging["estimated_charging_load_kwh"],
            "solar_surplus_kwh": np.nan,
            "calculation_status": (
                "Not calculable from selected datasets: no solar generation column or file is available."
            ),
        }
    )
    save_csv(solar_surplus, FEATURE_DIR / "solar_surplus.csv")

    price_signal = prices[
        ["timestamp_hour", "electricity_price_eur_per_kwh", "electricity_price_eur_per_mwh"]
    ].copy()
    q25 = price_signal["electricity_price_eur_per_kwh"].quantile(0.25)
    price_signal["low_price_window"] = price_signal["electricity_price_eur_per_kwh"] <= q25
    save_csv(price_signal, FEATURE_DIR / "hourly_price_signal.csv")

    model_ready = zonal_load[
        ["timestamp_hour", "zone_id", "demand_mw", "demand_kwh"]
    ].merge(
        prices[["timestamp_hour", "electricity_price_eur_per_kwh"]],
        on="timestamp_hour",
        how="left",
    )
    model_ready = model_ready.merge(
        hourly_charging[["timestamp_hour", "estimated_charging_load_kwh"]],
        on="timestamp_hour",
        how="left",
    )
    model_ready = model_ready.merge(
        city_hourly_load[["timestamp_hour", "city_electricity_demand_kwh"]],
        on="timestamp_hour",
        how="left",
    )
    model_ready["zone_hourly_demand_share"] = (
        model_ready["demand_kwh"] / model_ready["city_electricity_demand_kwh"]
    )
    model_ready["estimated_charging_load_kwh"] = (
        model_ready["estimated_charging_load_kwh"] * model_ready["zone_hourly_demand_share"]
    )
    model_ready["solar_generation_kwh"] = np.nan
    model_ready["solar_surplus_kwh"] = np.nan
    model_ready["estimated_charging_cost_eur"] = (
        model_ready["estimated_charging_load_kwh"]
        * model_ready["electricity_price_eur_per_kwh"]
    )
    model_ready = model_ready.rename(
        columns={
            "demand_mw": "zone_electricity_demand_mw",
            "demand_kwh": "zone_electricity_demand_kwh",
            "city_electricity_demand_kwh": "city_total_electricity_demand_kwh",
        }
    )
    save_csv(model_ready, FEATURE_DIR / "model_ready_hourly_table.csv")

    return {
        "hourly_charging": hourly_charging,
        "station_util": station_util,
        "charging_locations": charging_locations,
        "hub_charging_accessibility": hub_charging_accessibility,
        "zone_demand": zone_demand,
        "solar_surplus": solar_surplus,
        "price_signal": price_signal,
        "model_ready": model_ready,
    }


def create_hub_charging_accessibility(hubs, charging_points):
    required_hub_cols = {"latitude", "longitude", "station_id", "naam"}
    required_cp_cols = {"latitude", "longitude", "charging_point_id"}
    if not required_hub_cols.issubset(hubs.columns) or not required_cp_cols.issubset(charging_points.columns):
        return pd.DataFrame(
            {
                "station_id": hubs.get("station_id", pd.Series(dtype=object)),
                "calculation_status": "Not calculable: hub or charging point coordinates are missing.",
            }
        )

    valid_hubs = hubs.dropna(subset=["latitude", "longitude"]).copy()
    valid_points = charging_points.dropna(subset=["latitude", "longitude"]).copy()
    records = []
    cp_lat = valid_points["latitude"].to_numpy()
    cp_lon = valid_points["longitude"].to_numpy()
    cp_ids = valid_points["charging_point_id"].to_numpy()

    for _, hub in valid_hubs.iterrows():
        distances = haversine_km(hub["latitude"], hub["longitude"], cp_lat, cp_lon)
        nearest_idx = int(np.argmin(distances)) if len(distances) else None
        records.append(
            {
                "station_id": hub["station_id"],
                "station_name": hub.get("naam", ""),
                "hub_latitude": hub["latitude"],
                "hub_longitude": hub["longitude"],
                "nearest_charging_point_id": cp_ids[nearest_idx] if nearest_idx is not None else np.nan,
                "nearest_charging_point_distance_km": distances[nearest_idx] if nearest_idx is not None else np.nan,
                "charging_points_within_500m": int((distances <= 0.5).sum()) if len(distances) else 0,
                "charging_points_within_1km": int((distances <= 1.0).sum()) if len(distances) else 0,
                "charging_points_within_2km": int((distances <= 2.0).sum()) if len(distances) else 0,
            }
        )

    return pd.DataFrame(records)


def selected_file_listing():
    lines = []
    for number in [1, 2, 3, 5, 6, 7]:
        folder = find_dataset_dir(number)
        lines.append(f"## Dataset {number} Files Found")
        for path in sorted(folder.rglob("*")):
            if path.is_file():
                lines.append(f"- `{path.relative_to(ROOT).as_posix()}`")
        lines.append("")
    return lines


def write_inventory(inventory_items):
    lines = [
        "# Step 3 Data Inventory",
        "",
        "Datasets 1, 2, 3, 5, 6, and 7 were selected for preparation.",
        "",
    ]
    lines.extend(selected_file_listing())

    for item in inventory_items:
        dataset, file_name, row_count, col_count, columns, represents, useful, limitations = item
        main_cols = ", ".join(list(columns[:12]))
        if len(columns) > 12:
            main_cols += ", ..."
        lines.extend(
            [
                f"## {dataset}",
                f"- File name: `{file_name}`",
                f"- Rows and columns: {row_count:,} rows x {col_count:,} columns",
                f"- Main columns: {main_cols}",
                f"- Represents: {represents}",
                f"- Usefulness for scheduler: {useful}",
                f"- Obvious limitations: {limitations}",
                "",
            ]
        )

    (OUTPUT_DIR / "data_inventory.md").write_text("\n".join(lines), encoding="utf-8")
    print("Saved outputs/step3_preparation/data_inventory.md")


def write_report(features):
    generated = sorted(
        [p.relative_to(ROOT).as_posix() for p in OUTPUT_DIR.rglob("*") if p.is_file()]
    )
    lines = [
        "# Step 3 Preparation Report",
        "",
        "## Selected datasets",
        "Datasets selected: 1, 2, 3, 5, 6, and 7.",
        "",
        "These datasets support a proxy-based charging decision environment by combining mobility demand, shared mobility hub locations, existing EV charging infrastructure, grid congestion constraints, electricity load, and Dutch hourly electricity prices.",
        "",
        "## Cleaning performed",
        "- Standardized column names to lower snake case.",
        "- Parsed timestamps to hourly `timestamp_hour` where timestamps were available.",
        "- Converted numeric fields with decimal commas to numeric values.",
        "- Clipped impossible negative demand, capacity, and trip-count values to zero.",
        "- Extracted hub latitude and longitude from `geo_point_2d`.",
        "- Extracted existing EV charging point latitude and longitude from `geo_point_2d`.",
        "- Standardized charging point IDs, operator, status, address, connector count, and parking-space type where available.",
        "- Kept raw files untouched and wrote all prepared files under `outputs/step3_preparation/`.",
        "",
        "## Unit standardization",
        "- Power: `demand_mw` retained as MW; charging feature expressed as kWh per hour.",
        "- Energy: MWh fields converted to kWh where useful.",
        "- Prices: `Price (EUR/MWhe)` converted to `electricity_price_eur_per_kwh` by dividing by 1000.",
        "",
        "## Time resolution",
        "Hourly resolution was used for the load, price, estimated charging-load proxy, and modelling-ready table.",
        "",
        "## Spatial alignment",
        "Hub and existing charging point coordinates were standardized to latitude/longitude. OD demand uses Eindhoven district IDs. Electricity load uses zone IDs. No reliable district-to-zone mapping file is present in the selected datasets, so district-to-zone spatial joins were not forced.",
        "",
        "## Features created",
        "- `hourly_charging_load.csv`: estimated hourly charging demand proxy based on OD trip demand allocated over the observed hourly electricity load profile.",
        "- `station_utilization.csv`: hub capacity/location table with utilization marked unavailable because selected datasets contain no sessions or occupied-time data.",
        "- `charging_point_locations.csv`: cleaned existing EV charging point locations and key attributes.",
        "- `hub_charging_accessibility.csv`: nearest charging point distance and counts of charging points within 500 m, 1 km, and 2 km of each shared mobility hub.",
        "- `zone_demand.csv`: trip productions, attractions, and total demand per district from the OD matrix.",
        "- `solar_surplus.csv`: created with missing solar fields and a status column because no solar generation data exists in the selected datasets.",
        "- `hourly_price_signal.csv`: Dutch hourly electricity price and low-price-window flag.",
        "- `model_ready_hourly_table.csv`: hourly zone load joined with price and the estimated charging-load proxy.",
        "",
        "## Assumptions",
        f"- Estimated charging load uses {ASSUMED_KWH_PER_TRIP} kWh per OD trip and distributes total trip energy over the hourly city electricity load profile.",
        "- Dutch hourly price data was used because the project geography is Eindhoven / Netherlands.",
        "- Dataset 3 charging point `aansluitingen` is treated as connector count, not charger power.",
        "- Dataset 4 is not used because Dataset 5 already provides grid congestion and constraint information; Dataset 4 can be treated as a future extension if detailed grid asset geometry is needed.",
        "- The selected datasets do not include actual EV charging sessions, charger occupancy, vehicle state of charge, vehicle IDs, fleet size, or solar generation.",
        "",
        "## Problems or missing columns",
        "- Actual charging load cannot be observed from selected datasets.",
        "- Station utilization cannot be calculated as a real utilization rate without session, occupancy, or vehicle dwell-time data.",
        "- Solar surplus cannot be calculated without solar generation.",
        "- Dataset 3 provides charging point locations and connector counts, but no real-time charger occupation, session history, or charger power ratings.",
        "- Dataset 5 congestion files are useful constraints but do not directly map to the Eindhoven hub coordinates without an additional postcode/grid-area spatial join.",
        "",
        "## Generated files",
    ]
    lines.extend([f"- `{path}`" for path in generated])
    (OUTPUT_DIR / "step3_preparation_report.md").write_text("\n".join(lines), encoding="utf-8")
    print("Saved outputs/step3_preparation/step3_preparation_report.md")


def main():
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    FEATURE_DIR.mkdir(parents=True, exist_ok=True)

    d1_path, od, od_long = load_and_clean_dataset_1()
    d2_path, hubs = load_and_clean_dataset_2()
    d3_path, charging_points = load_and_clean_dataset_3()
    d5 = load_and_clean_dataset_5()
    d6_load_path, zonal_load, d6_dist_path, districts = load_and_clean_dataset_6()
    d7_path, prices = load_and_clean_dataset_7()
    features = create_features(od_long, hubs, charging_points, zonal_load, prices)

    d5_rows = sum(len(df) for _, df in d5.values())
    d5_columns = sorted({col for _, df in d5.values() for col in df.columns})

    inventory_items = [
        (
            "Dataset 1 - Mobility Demand (Origin-Destination)",
            d1_path.relative_to(ROOT).as_posix(),
            len(od),
            len(od.columns),
            list(od.columns),
            "An Eindhoven district origin-destination matrix with trip counts between 30 districts.",
            "Indicates where vehicle demand is produced and attracted, which helps prioritize charging availability by district demand.",
            "No timestamps, trip distances, vehicle IDs, or direct energy consumption.",
        ),
        (
            "Dataset 2 - Shared Mobility Hubs",
            d2_path.relative_to(ROOT).as_posix(),
            len(hubs),
            len(hubs.columns),
            list(hubs.columns),
            "Point locations and capacities for shared mobility hubs.",
            "Provides candidate station/hub locations and available capacity for placing or managing shared EV charging.",
            "No charger counts, plug power, real occupancy, or session history.",
        ),
        (
            "Dataset 3 - Existing EV Charging Points",
            d3_path.relative_to(ROOT).as_posix(),
            len(charging_points),
            len(charging_points.columns),
            list(charging_points.columns),
            "Existing EV charging point locations in Eindhoven, including status, operator, connector count, address, and coordinates where available.",
            "Shows where fleet vehicles can realistically charge and supports hub-to-charger accessibility analysis.",
            "Does not include real-time occupation, charging sessions, vehicle availability, or charger power ratings.",
        ),
        (
            "Dataset 5 - Grid Congestion & Constraints",
            "congestie_pc6.csv; projecten.csv; tennetcongestie.csv; tennetgebieden.csv; voedingsgebieden.csv",
            d5_rows,
            len(d5_columns),
            d5_columns,
            "Postcode, TenneT area, and feeding-area congestion/constraint indicators.",
            "Helps identify areas where charging should be limited, shifted, or planned carefully because grid capacity may be constrained.",
            "Mostly area/postcode based and not directly joined to hubs without extra spatial/postcode mapping.",
        ),
        (
            "Dataset 6 - Electricity Load (Demand)",
            f"{d6_load_path.relative_to(ROOT).as_posix()}; {d6_dist_path.relative_to(ROOT).as_posix()}",
            len(zonal_load) + len(districts),
            len(set(zonal_load.columns).union(districts.columns)),
            sorted(set(zonal_load.columns).union(districts.columns)),
            "Hourly zonal electricity demand and annual district electricity demand for Eindhoven.",
            "Provides demand profiles for congestion-aware scheduling and a time profile for charging-demand estimation.",
            "It is general electricity demand, not measured EV charging demand.",
        ),
        (
            "Dataset 7 - Electricity Prices",
            d7_path.relative_to(ROOT).as_posix(),
            len(prices),
            len(prices.columns),
            list(prices.columns),
            "Hourly Netherlands wholesale electricity prices.",
            "Enables cost-aware charging decisions and low-price charging windows.",
            "Wholesale prices do not include retail tariffs, taxes, grid fees, or operator contracts.",
        ),
    ]
    write_inventory(inventory_items)
    write_report(features)


if __name__ == "__main__":
    main()
