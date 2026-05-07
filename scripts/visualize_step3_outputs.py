from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
STEP3_DIR = ROOT / "outputs" / "step3_preparation"
FEATURE_DIR = STEP3_DIR / "features"
CLEAN_DIR = STEP3_DIR / "cleaned"
VIS_DIR = STEP3_DIR / "visualizations"


def save_plot(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout()
    plt.savefig(path, dpi=160, bbox_inches="tight")
    plt.close()
    print(f"Saved {path.relative_to(ROOT)}")


def plot_hourly_charging_load() -> None:
    df = pd.read_csv(FEATURE_DIR / "hourly_charging_load.csv", parse_dates=["timestamp_hour"])
    plt.figure(figsize=(10, 4.5))
    plt.plot(df["timestamp_hour"], df["estimated_charging_load_kwh"], color="#2563eb", linewidth=2)
    plt.title("Estimated Hourly Charging Load")
    plt.xlabel("Hour")
    plt.ylabel("Estimated charging load (kWh)")
    plt.grid(alpha=0.25)
    save_plot(VIS_DIR / "hourly_charging_load.png")


def plot_zone_demand() -> None:
    df = pd.read_csv(FEATURE_DIR / "zone_demand.csv")
    top = df.sort_values("total_trip_demand", ascending=False).head(12)
    plt.figure(figsize=(10, 5))
    plt.bar(top["district_id"], top["total_trip_demand"], color="#059669")
    plt.title("Top Districts by Mobility Demand")
    plt.xlabel("District")
    plt.ylabel("Total trip demand")
    plt.xticks(rotation=35, ha="right")
    plt.grid(axis="y", alpha=0.25)
    save_plot(VIS_DIR / "zone_demand_top12.png")


def plot_price_signal() -> None:
    df = pd.read_csv(FEATURE_DIR / "hourly_price_signal.csv", parse_dates=["timestamp_hour"])
    jan_2025 = df[(df["timestamp_hour"] >= "2025-01-01") & (df["timestamp_hour"] < "2025-01-08")]
    plt.figure(figsize=(10, 4.5))
    plt.plot(
        jan_2025["timestamp_hour"],
        jan_2025["electricity_price_eur_per_kwh"],
        color="#dc2626",
        linewidth=1.8,
    )
    low = jan_2025[jan_2025["low_price_window"]]
    plt.scatter(
        low["timestamp_hour"],
        low["electricity_price_eur_per_kwh"],
        color="#16a34a",
        s=18,
        label="Low-price window",
    )
    plt.title("Netherlands Hourly Electricity Price Signal")
    plt.xlabel("Hour")
    plt.ylabel("EUR/kWh")
    plt.legend()
    plt.grid(alpha=0.25)
    save_plot(VIS_DIR / "hourly_price_signal_jan2025.png")


def plot_hub_locations() -> None:
    hubs = pd.read_csv(CLEAN_DIR / "dataset2_shared_mobility_hubs_clean.csv")
    hubs = hubs.dropna(subset=["latitude", "longitude"])
    sizes = hubs["total_capacity"].fillna(1).clip(lower=1) * 18
    plt.figure(figsize=(7, 7))
    plt.scatter(hubs["longitude"], hubs["latitude"], s=sizes, alpha=0.7, color="#7c3aed")
    plt.title("Shared Mobility Hub Locations")
    plt.xlabel("Longitude")
    plt.ylabel("Latitude")
    plt.grid(alpha=0.25)
    save_plot(VIS_DIR / "shared_mobility_hub_locations.png")


def plot_charging_point_locations() -> None:
    charging = pd.read_csv(FEATURE_DIR / "charging_point_locations.csv")
    charging = charging.dropna(subset=["latitude", "longitude"])
    sizes = charging["connector_count"].fillna(1).clip(lower=1) * 14
    plt.figure(figsize=(7, 7))
    plt.scatter(
        charging["longitude"],
        charging["latitude"],
        s=sizes,
        alpha=0.55,
        color="#ea580c",
        edgecolors="none",
    )
    plt.title("Existing EV Charging Point Locations")
    plt.xlabel("Longitude")
    plt.ylabel("Latitude")
    plt.grid(alpha=0.25)
    save_plot(VIS_DIR / "existing_ev_charging_point_locations.png")


def plot_hub_vs_charging_points() -> None:
    hubs = pd.read_csv(CLEAN_DIR / "dataset2_shared_mobility_hubs_clean.csv")
    charging = pd.read_csv(FEATURE_DIR / "charging_point_locations.csv")
    hubs = hubs.dropna(subset=["latitude", "longitude"])
    charging = charging.dropna(subset=["latitude", "longitude"])
    plt.figure(figsize=(7, 7))
    plt.scatter(
        charging["longitude"],
        charging["latitude"],
        s=18,
        alpha=0.35,
        color="#ea580c",
        label="EV charging point",
    )
    plt.scatter(
        hubs["longitude"],
        hubs["latitude"],
        s=55,
        alpha=0.85,
        color="#2563eb",
        label="Shared mobility hub",
    )
    plt.title("Shared Mobility Hubs vs Existing EV Charging Points")
    plt.xlabel("Longitude")
    plt.ylabel("Latitude")
    plt.legend()
    plt.grid(alpha=0.25)
    save_plot(VIS_DIR / "hub_vs_charging_points_map.png")


def plot_connector_count_distribution() -> None:
    charging = pd.read_csv(FEATURE_DIR / "charging_point_locations.csv")
    connector_count = charging["connector_count"].dropna()
    plt.figure(figsize=(8, 4.5))
    plt.hist(connector_count, bins=range(1, int(connector_count.max()) + 3), color="#ea580c", edgecolor="white")
    plt.title("Charging Point Connector Count Distribution")
    plt.xlabel("Connector count")
    plt.ylabel("Number of charging points")
    plt.grid(axis="y", alpha=0.25)
    save_plot(VIS_DIR / "charging_connector_count_distribution.png")


def plot_station_capacity() -> None:
    hubs = pd.read_csv(CLEAN_DIR / "dataset2_shared_mobility_hubs_clean.csv")
    plt.figure(figsize=(8, 4.5))
    plt.hist(hubs["total_capacity"].dropna(), bins=12, color="#0891b2", edgecolor="white")
    plt.title("Shared Mobility Hub Capacity Distribution")
    plt.xlabel("Total hub capacity")
    plt.ylabel("Number of hubs")
    plt.grid(axis="y", alpha=0.25)
    save_plot(VIS_DIR / "station_capacity_distribution.png")


def plot_model_ready_zone_load() -> None:
    model = pd.read_csv(FEATURE_DIR / "model_ready_hourly_table.csv", parse_dates=["timestamp_hour"])
    summary = (
        model.groupby("timestamp_hour", as_index=False)
        .agg(
            city_demand_kwh=("zone_electricity_demand_kwh", "sum"),
            estimated_charging_kwh=("estimated_charging_load_kwh", "sum"),
        )
        .sort_values("timestamp_hour")
    )
    plt.figure(figsize=(10, 4.5))
    plt.plot(summary["timestamp_hour"], summary["city_demand_kwh"] / 1000, label="City demand (MWh)", color="#0f766e")
    plt.plot(summary["timestamp_hour"], summary["estimated_charging_kwh"] / 1000, label="Estimated charging (MWh)", color="#f97316")
    plt.title("Model-Ready Hourly Demand and Charging Proxy")
    plt.xlabel("Hour")
    plt.ylabel("Energy (MWh)")
    plt.legend()
    plt.grid(alpha=0.25)
    save_plot(VIS_DIR / "model_ready_hourly_summary.png")


def main() -> None:
    VIS_DIR.mkdir(parents=True, exist_ok=True)
    plot_hourly_charging_load()
    plot_zone_demand()
    plot_price_signal()
    plot_hub_locations()
    plot_charging_point_locations()
    plot_hub_vs_charging_points()
    plot_connector_count_distribution()
    plot_station_capacity()
    plot_model_ready_zone_load()


if __name__ == "__main__":
    main()
