"""Offline-first analytical helpers used by the CivicPulse dashboard."""
from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path

import duckdb
import pandas as pd


DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def _read_csv(name: str) -> pd.DataFrame:
    """Read one bundled synthetic data file and add explicit provenance."""
    frame = pd.read_csv(DATA_DIR / name)
    frame["date"] = pd.to_datetime(frame["date"], errors="coerce")
    frame["data_origin"] = "synthetic_demo"
    frame["source_name"] = "CivicPulse bundled synthetic demonstration data"
    frame["source_url"] = ""
    frame["retrieved_at"] = pd.NaT
    return frame


def load_demo_datasets() -> dict[str, pd.DataFrame]:
    """Load bundled datasets. Every record is explicitly synthetic."""
    return {
        "air_quality": _read_csv("air_quality_sample.csv"),
        "weather": _read_csv("weather_sample.csv"),
        "transport": _read_csv("transport_sample.csv"),
    }


def available_cities(datasets: dict[str, pd.DataFrame]) -> list[str]:
    """Return the sorted union of city names across the supplied datasets."""
    values = set()
    for frame in datasets.values():
        if "city" in frame:
            values.update(frame["city"].dropna().astype(str))
    return sorted(values)


def filter_datasets(
    datasets: dict[str, pd.DataFrame],
    cities: Iterable[str],
    start: pd.Timestamp,
    end: pd.Timestamp,
) -> dict[str, pd.DataFrame]:
    """Filter each dataset using the same city and inclusive date range."""
    selected = set(cities)
    result: dict[str, pd.DataFrame] = {}
    for name, frame in datasets.items():
        mask = frame["date"].between(pd.Timestamp(start), pd.Timestamp(end))
        if selected:
            mask &= frame["city"].isin(selected)
        result[name] = frame.loc[mask].copy()
    return result


def quality_summary(datasets: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Build a concise, comparable data-quality table."""
    rows = []
    for name, frame in datasets.items():
        duplicate_count = int(frame.duplicated().sum())
        total_cells = max(frame.shape[0] * frame.shape[1], 1)
        rows.append(
            {
                "dataset": name.replace("_", " ").title(),
                "records": len(frame),
                "missing_values": int(frame.isna().sum().sum()),
                "missing_rate_pct": round(frame.isna().sum().sum() / total_cells * 100, 1),
                "duplicate_rows": duplicate_count,
                "origin": ", ".join(sorted(frame["data_origin"].dropna().unique())) if not frame.empty else "n/a",
            }
        )
    return pd.DataFrame(rows)


def city_metric_comparison(datasets: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Use DuckDB to calculate city-level summaries for each displayed metric."""
    air = datasets["air_quality"]
    weather = datasets["weather"]
    transport = datasets["transport"]
    with duckdb.connect(":memory:") as conn:
        conn.register("air", air)
        conn.register("weather", weather)
        conn.register("transport", transport)
        return conn.execute(
            """
            WITH cities AS (
                SELECT city, state FROM air
                UNION
                SELECT city, state FROM weather
                UNION
                SELECT city, state FROM transport
            ), a AS (
                SELECT city, state, avg(aqi) AS avg_aqi, avg(value) AS avg_pm25 FROM air GROUP BY city, state
            ), w AS (
                SELECT city, state, avg(temperature) AS avg_temperature_f, avg(humidity) AS avg_humidity_pct FROM weather GROUP BY city, state
            ), t AS (
                SELECT city, state, avg(volume) AS avg_daily_ridership FROM transport GROUP BY city, state
            )
            SELECT c.city, c.state,
                   round(a.avg_aqi, 1) AS avg_aqi,
                   round(a.avg_pm25, 1) AS avg_pm25_ug_m3,
                   round(w.avg_temperature_f, 1) AS avg_temperature_f,
                   round(w.avg_humidity_pct, 1) AS avg_humidity_pct,
                   round(t.avg_daily_ridership, 0) AS avg_daily_ridership
            FROM cities c
            LEFT JOIN a USING (city, state)
            LEFT JOIN w USING (city, state)
            LEFT JOIN t USING (city, state)
            ORDER BY c.city
            """
        ).df()


def city_locations() -> pd.DataFrame:
    """Static city centroids for the bundled demo; not observation locations."""
    return pd.DataFrame(
        [
            {"city": "New York", "state": "NY", "lat": 40.7128, "lon": -74.0060},
            {"city": "Los Angeles", "state": "CA", "lat": 34.0522, "lon": -118.2437},
            {"city": "Chicago", "state": "IL", "lat": 41.8781, "lon": -87.6298},
        ]
    )


def analysis_report(datasets: dict[str, pd.DataFrame], comparison: pd.DataFrame) -> str:
    """Create a transparent, downloadable Markdown analysis summary."""
    lines = [
        "# CivicPulse analysis summary",
        "",
        "## Data status",
        "All observations in this report are **synthetic demonstration data** bundled with CivicPulse.",
        "They are not measured air quality, weather, or transportation observations.",
        "",
        "## Filtered coverage",
    ]
    for name, frame in datasets.items():
        coverage = "no records" if frame.empty else f"{frame['date'].min().date()} to {frame['date'].max().date()}"
        lines.append(f"- {name.replace('_', ' ').title()}: {len(frame):,} records; {coverage}.")
    lines.extend(["", "## City comparison", "", comparison.to_markdown(index=False), "", "## Interpretation limits", ""])
    lines.append("These descriptive aggregates do not establish causal relationships between mobility, weather, and air quality.")
    return "\n".join(lines)


def combined_csv(datasets: dict[str, pd.DataFrame]) -> str:
    """Produce a reproducible ZIP-free CSV-friendly combined export."""
    named_frames = []
    for name, frame in datasets.items():
        export = frame.copy()
        export.insert(0, "dataset", name)
        named_frames.append(export)
    return pd.concat(named_frames, ignore_index=True, sort=False).to_csv(index=False)
