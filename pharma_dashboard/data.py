from __future__ import annotations

from functools import lru_cache
from io import StringIO

import numpy as np
import pandas as pd


DATA_YEARS = list(range(2021, 2026))
TRANSACTIONS_PER_SEGMENT = 6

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
    "Pulmovia": {"category": "Respiratory", "price": 148.0, "demand": 1.08, "growth": 0.072},
    "Renalyx": {"category": "Renal Care", "price": 268.0, "demand": 0.76, "growth": 0.091},
    "Glycora": {"category": "Endocrinology", "price": 126.0, "demand": 1.34, "growth": 0.064},
    "Antivara": {"category": "Infectious Disease", "price": 204.0, "demand": 0.88, "growth": 0.083},
}

REGIONS = {
    "North America": 1.25,
    "Europe": 1.06,
    "APAC": 1.14,
    "LATAM": 0.68,
    "Middle East & Africa": 0.74,
    "Australia & New Zealand": 0.62,
}

CHANNELS = {
    "Hospital": 1.28,
    "Distributor": 1.0,
    "Specialty Pharmacy": 0.82,
    "Government Tender": 0.9,
}


@lru_cache(maxsize=4)
def _generate_sample_sales(seed: int) -> pd.DataFrame:
    """Create deterministic transaction-level commercial sales for five complete years."""
    rng = np.random.default_rng(seed)
    rows: list[dict] = []
    months = pd.date_range(f"{DATA_YEARS[0]}-01-01", f"{DATA_YEARS[-1]}-12-01", freq="MS")

    for date in months:
        year_offset = date.year - DATA_YEARS[0]
        seasonality = 1 + 0.08 * np.sin((date.month - 1) / 12 * 2 * np.pi)
        for drug_index, (drug, details) in enumerate(DRUGS.items(), start=1):
            annual_growth = (1 + details["growth"]) ** year_offset
            for region_index, (region, region_factor) in enumerate(REGIONS.items(), start=1):
                regional_growth = 1 + year_offset * (0.018 if region == "APAC" else 0.006)
                for channel_index, (channel, channel_factor) in enumerate(CHANNELS.items(), start=1):
                    for transaction_number in range(1, TRANSACTIONS_PER_SEGMENT + 1):
                        transaction_date = date + pd.Timedelta(days=int(rng.integers(0, 28)))
                        noise = rng.normal(1.0, 0.075)
                        base_units = (
                            430
                            * details["demand"]
                            * region_factor
                            * channel_factor
                            / TRANSACTIONS_PER_SEGMENT
                        )
                        units = max(
                            5,
                            round(
                                base_units
                                * annual_growth
                                * regional_growth
                                * seasonality
                                * noise
                            ),
                        )
                        price = details["price"] * (1.025**year_offset) * rng.normal(1.0, 0.012)
                        revenue = units * price

                        cogs_ratio = 0.39 + rng.normal(0, 0.015)
                        marketing_ratio = (
                            0.075
                            + (0.015 if drug == "Oncora" else 0)
                            + rng.normal(0, 0.008)
                        )
                        distribution_ratio = (
                            0.055
                            + (0.012 if region == "LATAM" else 0)
                            + rng.normal(0, 0.006)
                        )
                        operating_ratio = 0.105 + rng.normal(0, 0.008)

                        rows.append(
                            {
                                "transaction_id": (
                                    f"NSH-{date:%Y%m}-{drug_index:02d}-{region_index:02d}-"
                                    f"{channel_index:02d}-{transaction_number:02d}"
                                ),
                                "date": transaction_date,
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


def generate_sample_sales(seed: int = 41) -> pd.DataFrame:
    """Return an isolated copy of the cached sample commercial dataset."""
    return _generate_sample_sales(seed).copy(deep=True)


@lru_cache(maxsize=1)
def sample_csv() -> bytes:
    buffer = StringIO()
    generate_sample_sales().to_csv(buffer, index=False)
    return buffer.getvalue().encode("utf-8")
