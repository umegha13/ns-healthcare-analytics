from __future__ import annotations

import numpy as np
import pandas as pd

from pharma_dashboard.data import EXPECTED_COLUMNS


def prepare_sales_data(uploaded_file) -> pd.DataFrame:
    data = pd.read_csv(uploaded_file)
    missing = sorted(set(EXPECTED_COLUMNS) - set(data.columns))
    if missing:
        raise ValueError("The uploaded CSV is missing required columns: " + ", ".join(missing))

    data = data.copy()
    data["date"] = pd.to_datetime(data["date"], errors="coerce")
    if data["date"].isna().any():
        raise ValueError("Some date values could not be parsed. Use ISO dates such as 2025-01-01.")

    numeric = [
        "units_sold",
        "unit_price",
        "revenue",
        "cogs",
        "marketing_cost",
        "distribution_cost",
        "operating_cost",
    ]
    for column in numeric:
        data[column] = pd.to_numeric(data[column], errors="coerce")
    if data[numeric].isna().any().any():
        raise ValueError("One or more numeric fields contain invalid values.")
    if (data[numeric] < 0).any().any():
        raise ValueError("Sales and cost fields cannot contain negative values.")

    data["gross_profit"] = data["revenue"] - data["cogs"]
    data["net_profit"] = (
        data["gross_profit"]
        - data["marketing_cost"]
        - data["distribution_cost"]
        - data["operating_cost"]
    )
    return data


def apply_filters(data, start_date, end_date, drugs, regions, channels):
    result = data[
        (data["date"].dt.date >= start_date) & (data["date"].dt.date <= end_date)
    ].copy()
    if drugs:
        result = result[result["drug"].isin(drugs)]
    if regions:
        result = result[result["region"].isin(regions)]
    if channels:
        result = result[result["channel"].isin(channels)]
    return result


def _safe_growth(current: float, previous: float) -> float:
    if previous == 0:
        return 0.0
    return (current / previous - 1) * 100


def calculate_kpis(data: pd.DataFrame) -> dict[str, float]:
    latest_year = int(data["date"].dt.year.max())
    current = data[data["date"].dt.year == latest_year]
    previous = data[data["date"].dt.year == latest_year - 1]
    if previous.empty:
        previous = data[data["date"].dt.year < latest_year]

    revenue = current["revenue"].sum()
    gross_profit = current["gross_profit"].sum()
    net_profit = current["net_profit"].sum()
    previous_revenue = previous["revenue"].sum()
    previous_profit = previous["net_profit"].sum()

    gross_margin = gross_profit / revenue * 100 if revenue else 0
    net_margin = net_profit / revenue * 100 if revenue else 0
    previous_margin = previous_profit / previous_revenue * 100 if previous_revenue else 0
    return {
        "revenue": revenue,
        "gross_profit": gross_profit,
        "net_profit": net_profit,
        "gross_margin": gross_margin,
        "net_margin": net_margin,
        "revenue_growth": _safe_growth(revenue, previous_revenue),
        "profit_growth": _safe_growth(net_profit, previous_profit),
        "margin_change": net_margin - previous_margin,
    }


def _minmax(series: pd.Series, reverse: bool = False) -> pd.Series:
    spread = series.max() - series.min()
    result = pd.Series(0.5, index=series.index) if spread == 0 else (series - series.min()) / spread
    return 1 - result if reverse else result


def build_investment_recommendations(data: pd.DataFrame) -> pd.DataFrame:
    yearly = (
        data.assign(year=data["date"].dt.year)
        .groupby(["drug", "region", "year"], as_index=False)
        .agg(revenue=("revenue", "sum"), net_profit=("net_profit", "sum"))
    )
    rows = []
    for (drug, region), group in yearly.groupby(["drug", "region"]):
        group = group.sort_values("year")
        first_revenue = group.iloc[0]["revenue"]
        last_revenue = group.iloc[-1]["revenue"]
        periods = max(1, int(group.iloc[-1]["year"] - group.iloc[0]["year"]))
        growth = ((last_revenue / first_revenue) ** (1 / periods) - 1) * 100 if first_revenue else 0
        margin = group["net_profit"].sum() / group["revenue"].sum() * 100
        volatility = group["revenue"].pct_change().dropna().std() * 100
        rows.append(
            {
                "drug": drug,
                "region": region,
                "revenue": last_revenue,
                "growth": growth,
                "margin": margin,
                "volatility": 0 if pd.isna(volatility) else volatility,
            }
        )

    result = pd.DataFrame(rows)
    result["score"] = 100 * (
        0.38 * _minmax(result["growth"])
        + 0.30 * _minmax(result["margin"])
        + 0.22 * _minmax(result["revenue"])
        + 0.10 * _minmax(result["volatility"], reverse=True)
    )

    def priority(score: float) -> str:
        if score >= 70:
            return "High Priority"
        if score >= 45:
            return "Medium Priority"
        return "Monitor"

    def reasons(row) -> list[str]:
        values = []
        values.append("Strong growth" if row.growth >= result["growth"].median() else "Moderate growth")
        values.append("Healthy margin" if row.margin >= result["margin"].median() else "Margin improvement needed")
        values.append("Stable demand" if row.volatility <= result["volatility"].median() else "Demand volatility to monitor")
        return values

    result["priority"] = result["score"].apply(priority)
    result["reasons"] = result.apply(reasons, axis=1)
    return result.sort_values(["score", "revenue"], ascending=False).reset_index(drop=True)


def forecast_revenue(data: pd.DataFrame, years: int = 3) -> pd.DataFrame:
    annual = data.assign(year=data["date"].dt.year).groupby("year")["revenue"].sum().sort_index()
    x = np.arange(len(annual))
    if len(annual) > 1:
        slope, intercept = np.polyfit(x, annual.values, 1)
        fitted = slope * x + intercept
        residual = float(np.std(annual.values - fitted))
    else:
        slope, intercept, residual = 0.0, float(annual.iloc[0]), 0.0

    future_years = np.arange(int(annual.index.max()) + 1, int(annual.index.max()) + years + 1)
    future_x = np.arange(len(annual), len(annual) + years)
    forecast = np.maximum(0, slope * future_x + intercept)
    return pd.DataFrame(
        {
            "year": future_years,
            "forecast": forecast,
            "lower": np.maximum(0, forecast - 1.28 * residual),
            "upper": forecast + 1.28 * residual,
        }
    )
