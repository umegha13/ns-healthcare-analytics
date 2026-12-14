from pharma_dashboard.analytics import build_investment_recommendations, forecast_revenue
from pharma_dashboard.charts import (
    INK,
    LABEL,
    channel_mix_chart,
    investment_mix_chart,
    profit_loss_chart,
    regional_heatmap,
    regional_performance_chart,
    revenue_margin_chart,
    revenue_projection_chart,
    sales_by_drug_chart,
    trend_chart,
)
from pharma_dashboard.data import generate_synthetic_sales


def test_all_charts_use_high_contrast_labels_and_legends():
    data = generate_synthetic_sales()
    recommendations = build_investment_recommendations(data)
    projection = forecast_revenue(data)
    figures = [
        trend_chart(data),
        trend_chart(data, group="drug"),
        sales_by_drug_chart(data),
        regional_performance_chart(data),
        profit_loss_chart(data),
        regional_heatmap(data),
        revenue_margin_chart(data),
        revenue_margin_chart(data, show_risk=True),
        channel_mix_chart(data),
        revenue_projection_chart(projection),
        investment_mix_chart(recommendations),
    ]

    for figure in figures:
        assert figure.layout.title.font.color == INK
        assert figure.layout.font.color == LABEL
        assert figure.layout.legend.font.color == INK
        assert figure.layout.xaxis.tickfont.color == LABEL
        assert figure.layout.yaxis.tickfont.color == LABEL
