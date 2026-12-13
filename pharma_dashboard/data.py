from __future__ import annotations

from io import StringIO

import numpy as np
import pandas as pd


DATA_YEARS = list(range(2021, 2026))

EXPECTED_COLUMNS = [
    "date",
    "drug",
    "category",
    "region",
    "channel",
    "units_sold",
    "unit_price",
    "revenue",
    "cogs",
    "marketing_cost",
    "distribution_cost",
    "operating_cost",
]

DRUGS = {
    "Cardiovex": {"category": "Cardiovascular", "price": 182.0, "demand": 1.26, "growth": 0.13},
    "Oncora": {"category": "Oncology", "price": 420.0, "demand": 0.82, "growth": 0.105},
    "Neurofenix": {"category": "Neurology", "price": 235.0, "demand": 0.96, "growth": 0.08},
    "Immunara": {"category": "Immunology", "price": 310.0, "demand": 0.72, "growth": 0.035},
}

REGIONS = {
    "North America": 1.25,
    "Europe": 1.06,
    "APAC": 1.14,
    "LATAM": 0.68,
}

CHANNELS = {
    "Hospital": 1.28,
    "Distributor": 1.0,
    "Specialty Pharmacy": 0.82,
}


def generate_synthetic_sales(seed: int = 41) -> pd.DataFrame:
    """Create deterministic monthly commercial sales for five complete years."""
    rng = np.random.default_rng(seed)
    rows: list[dict] = []
    months = pd.date_range(f"{DATA_YEARS[0]}-01-01", f"{DATA_YEARS[-1]}-12-01", freq="MS")

    for date in months:
        year_offset = date.year - DATA_YEARS[0]
        seasonality = 1 + 0.08 * np.sin((date.month - 1) / 12 * 2 * np.pi)
        for drug, details in DRUGS.items():
            annual_growth = (1 + details["growth"]) ** year_offset
            for region, region_factor in REGIONS.items():
                regional_growth = 1 + year_offset * (0.018 if region == "APAC" else 0.006)
                for channel, channel_factor in CHANNELS.items():
                    noise = rng.normal(1.0, 0.055)
                    base_units = 430 * details["demand"] * region_factor * channel_factor
                    units = max(35, round(base_units * annual_growth * regional_growth * seasonality * noise))
                    price = details["price"] * (1.025**year_offset) * rng.normal(1.0, 0.008)
                    revenue = units * price

                    cogs_ratio = 0.39 + rng.normal(0, 0.012)
                    marketing_ratio = 0.075 + (0.015 if drug == "Oncora" else 0) + rng.normal(0, 0.006)
                    distribution_ratio = 0.055 + (0.012 if region == "LATAM" else 0) + rng.normal(0, 0.004)
                    operating_ratio = 0.105 + rng.normal(0, 0.006)

                    rows.append(
                        {
                            "date": date,
                            "drug": drug,
                            "category": details["category"],
                            "region": region,
                            "channel": channel,
                            "units_sold": units,
                            "unit_price": round(price, 2),
                            "revenue": round(revenue, 2),
                            "cogs": round(revenue * cogs_ratio, 2),
                            "marketing_cost": round(revenue * marketing_ratio, 2),
                            "distribution_cost": round(revenue * distribution_ratio, 2),
                            "operating_cost": round(revenue * operating_ratio, 2),
                        }
                    )

    data = pd.DataFrame(rows)
    data["gross_profit"] = data["revenue"] - data["cogs"]
    data["net_profit"] = (
        data["gross_profit"]
        - data["marketing_cost"]
        - data["distribution_cost"]
        - data["operating_cost"]
    )
    return data


def sample_csv() -> bytes:
    buffer = StringIO()
    generate_synthetic_sales().head(120).to_csv(buffer, index=False)
    return buffer.getvalue().encode("utf-8")
