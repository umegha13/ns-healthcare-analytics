from pharma_dashboard.analytics import (
    build_investment_recommendations,
    calculate_kpis,
    forecast_revenue,
)
from pharma_dashboard.data import (
    CHANNELS,
    DATA_YEARS,
    DRUGS,
    REGIONS,
    TRANSACTIONS_PER_SEGMENT,
    generate_sample_sales,
)


def test_generated_data_and_kpis_are_valid():
    data = generate_sample_sales()
    expected_rows = (
        len(DATA_YEARS)
        * 12
        * len(DRUGS)
        * len(REGIONS)
        * len(CHANNELS)
        * TRANSACTIONS_PER_SEGMENT
    )
    assert len(data) == expected_rows == 69_120
    assert data["transaction_id"].is_unique
    assert data["date"].dt.year.nunique() == 5
    assert (data["revenue"] > 0).all()

    kpis = calculate_kpis(data)
    assert kpis["revenue"] > 0
    assert kpis["gross_profit"] > kpis["net_profit"] > 0
    assert 0 < kpis["net_margin"] < 100


def test_recommendations_are_ranked_and_explained():
    recommendations = build_investment_recommendations(generate_sample_sales())
    assert len(recommendations) == len(DRUGS) * len(REGIONS)
    assert recommendations["score"].between(0, 100).all()
    assert recommendations["score"].is_monotonic_decreasing
    assert recommendations["reasons"].apply(len).eq(3).all()


def test_forecast_has_three_future_years():
    forecast = forecast_revenue(generate_sample_sales())
    assert forecast["year"].tolist() == [2026, 2027, 2028]
    assert (forecast["lower"] <= forecast["forecast"]).all()
    assert (forecast["forecast"] <= forecast["upper"]).all()
