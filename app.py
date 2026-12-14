from __future__ import annotations

import streamlit as st

from pharma_dashboard.analytics import (
    apply_filters,
    build_investment_recommendations,
    calculate_kpis,
    forecast_revenue,
    prepare_sales_data,
)
from pharma_dashboard.charts import (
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
from pharma_dashboard.data import (
    DATA_YEARS,
    EXPECTED_COLUMNS,
    generate_sample_sales,
    sample_csv,
)


st.set_page_config(
    page_title="NS Healthcare | Sales & Growth Analytics",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)


def inject_styles() -> None:
    st.markdown(
        """
        <style>
        :root {
            --navy: #123f66;
            --teal: #16a89b;
            --ink: #17212b;
            --muted: #657382;
            --panel: #ffffff;
            --canvas: #f3f7fa;
            --border: #d9e3ea;
        }
        .stApp { background: var(--canvas); }
        [data-testid="stSidebar"] { background: #eef4f7; }
        [data-testid="stSidebar"] [role="radiogroup"] label,
        [data-testid="stSidebar"] [role="radiogroup"] label p,
        [data-testid="stSidebar"] [role="radiogroup"] label span {
            color: var(--ink) !important;
            opacity: 1 !important;
        }
        [data-testid="stSidebar"] [role="radiogroup"] label {
            font-weight: 600;
        }
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3 { color: var(--navy); }
        .app-header {
            background: linear-gradient(115deg, #103b61, #175b7b);
            color: white;
            padding: 1.15rem 1.5rem;
            border-radius: 14px;
            margin-bottom: 1rem;
            box-shadow: 0 8px 24px rgba(18, 63, 102, .14);
        }
        .app-header h1 { margin: 0; font-size: 2rem; }
        .app-header p { margin: .3rem 0 0; opacity: .88; }
        .section-title {
            color: var(--navy) !important;
            opacity: 1 !important;
            margin: .25rem 0 .7rem;
            font-weight: 750;
        }
        [data-testid="stMain"] [data-testid="stHeading"] h3,
        [data-testid="stMain"] h3 {
            color: var(--navy) !important;
            opacity: 1 !important;
            font-weight: 750 !important;
        }
        div[data-testid="stMetric"] {
            background: var(--panel);
            border: 1px solid var(--border);
            padding: .8rem 1rem;
            border-radius: 12px;
            box-shadow: 0 3px 12px rgba(26, 57, 78, .05);
        }
        div[data-testid="stMetric"] [data-testid="stMetricLabel"],
        div[data-testid="stMetric"] [data-testid="stMetricLabel"] p {
            color: #3f5060 !important;
            opacity: 1 !important;
            font-weight: 650 !important;
        }
        div[data-testid="stMetric"] [data-testid="stMetricValue"],
        div[data-testid="stMetric"] [data-testid="stMetricValue"] > div {
            color: #102a43 !important;
            opacity: 1 !important;
            font-weight: 750 !important;
        }
        div[data-testid="stMetric"] [data-testid="stMetricDelta"] {
            opacity: 1 !important;
            font-weight: 650 !important;
        }
        [data-testid="stMain"] [data-testid="stCaptionContainer"],
        [data-testid="stMain"] [data-testid="stCaptionContainer"] p {
            color: #526474 !important;
            opacity: 1 !important;
            font-weight: 550 !important;
        }
        [data-testid="stTabs"] button[role="tab"],
        button[data-baseweb="tab"] {
            color: #263746 !important;
            -webkit-text-fill-color: #263746 !important;
            opacity: 1 !important;
            font-weight: 650 !important;
        }
        [data-testid="stTabs"] button[role="tab"] *,
        button[data-baseweb="tab"] * {
            color: inherit !important;
            -webkit-text-fill-color: inherit !important;
            opacity: 1 !important;
            font-weight: inherit !important;
        }
        [data-testid="stTabs"] button[role="tab"][aria-selected="false"],
        [data-testid="stTabs"] button[role="tab"][aria-selected="false"] *,
        button[data-baseweb="tab"][aria-selected="false"],
        button[data-baseweb="tab"][aria-selected="false"] * {
            color: #263746 !important;
            -webkit-text-fill-color: #263746 !important;
            opacity: 1 !important;
        }
        [data-testid="stTabs"] button[role="tab"][aria-selected="true"],
        [data-testid="stTabs"] button[role="tab"][aria-selected="true"] *,
        button[data-baseweb="tab"][aria-selected="true"],
        button[data-baseweb="tab"][aria-selected="true"] * {
            color: #087f75 !important;
            -webkit-text-fill-color: #087f75 !important;
        }
        [data-testid="stTabs"] button[role="tab"]:hover,
        button[data-baseweb="tab"]:hover {
            color: var(--navy) !important;
            -webkit-text-fill-color: var(--navy) !important;
            background: #e7f3f3 !important;
        }
        [data-baseweb="tab-highlight"] {
            background-color: var(--teal) !important;
        }
        .recommendation-card {
            background: white;
            border: 1px solid var(--border);
            border-left: 5px solid var(--teal);
            padding: .85rem 1rem;
            border-radius: 10px;
            margin: .55rem 0;
        }
        .recommendation-card h4 { color: var(--navy); margin: 0 0 .35rem; }
        .recommendation-card p { color: var(--muted); margin: .15rem 0; }
        .priority-high { color: #087f5b; font-weight: 750; }
        .priority-medium { color: #b06a00; font-weight: 750; }
        .priority-monitor { color: #657382; font-weight: 750; }
        .notice {
            padding: .7rem .9rem;
            background: #e7f7f4;
            border: 1px solid #b8e8df;
            border-radius: 9px;
            color: #155e57;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


@st.cache_data(show_spinner=False)
def load_sample_data():
    return generate_sample_sales()


def money(value: float) -> str:
    if abs(value) >= 1_000_000:
        return f"${value / 1_000_000:,.1f}M"
    if abs(value) >= 1_000:
        return f"${value / 1_000:,.1f}K"
    return f"${value:,.0f}"


def render_header() -> None:
    st.markdown(
        """
        <div class="app-header">
          <h1>NS Healthcare</h1>
          <p>NS Healthcare helps make critical medicines accessible across markets. This dashboard gives its commercial teams clear sales, profitability, and growth insights for informed investment planning.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpis(data) -> None:
    kpis = calculate_kpis(data)
    cols = st.columns(4)
    metrics = [
        (
            "Revenue",
            money(kpis["revenue"]),
            f'{kpis["revenue_growth"]:+.1f}% YoY',
            "Total revenue for the latest year in the current filters. For generated sample data, revenue equals units sold × unit price.",
        ),
        (
            "Gross Profit",
            money(kpis["gross_profit"]),
            f'{kpis["gross_margin"]:.1f}% margin',
            "Gross Profit = Revenue − Cost of Goods Sold (COGS), calculated for the latest year in the current filters.",
        ),
        (
            "Net Profit / Loss",
            money(kpis["net_profit"]),
            f'{kpis["profit_growth"]:+.1f}% YoY',
            "Net Profit/Loss = Gross Profit − Marketing Cost − Distribution Cost − Operating Cost.",
        ),
        (
            "Net Profit Margin",
            f'{kpis["net_margin"]:.1f}%',
            f'{kpis["margin_change"]:+.1f} pp YoY',
            "Net Profit Margin = Net Profit/Loss ÷ Revenue × 100 for the latest year in the current filters.",
        ),
    ]
    for column, (label, value, delta, help_text) in zip(cols, metrics):
        column.metric(label, value, delta, help=help_text)


def render_executive_overview(data) -> None:
    st.markdown('<h2 class="section-title">Executive Overview</h2>', unsafe_allow_html=True)
    render_kpis(data)
    st.caption("Select a tab to inspect one chart at a time.")

    trend, drug, region, pnl = st.tabs(
        ["5-Year Trend", "Sales by Drug", "Regional Performance", "Profit & Loss"]
    )
    with trend:
        st.plotly_chart(trend_chart(data), width="stretch")
    with drug:
        st.plotly_chart(sales_by_drug_chart(data), width="stretch")
    with region:
        st.plotly_chart(regional_performance_chart(data), width="stretch")
    with pnl:
        st.plotly_chart(profit_loss_chart(data), width="stretch")


def render_product_analysis(data) -> None:
    st.markdown(
        '<h2 class="section-title">Product &amp; Regional Analysis</h2>',
        unsafe_allow_html=True,
    )

    summary = (
        data.groupby("drug", as_index=False)
        .agg(
            Revenue=("revenue", "sum"),
            Gross_Profit=("gross_profit", "sum"),
            Net_Profit=("net_profit", "sum"),
            Units=("units_sold", "sum"),
        )
    )
    summary["Margin"] = summary["Net_Profit"] / summary["Revenue"] * 100
    summary = summary.sort_values("Revenue", ascending=False)
    display = summary.rename(
        columns={"drug": "Drug", "Gross_Profit": "Gross Profit", "Net_Profit": "Net Profit"}
    )
    st.dataframe(
        display.style.format(
            {
                "Revenue": "${:,.0f}",
                "Gross Profit": "${:,.0f}",
                "Net Profit": "${:,.0f}",
                "Units": "{:,.0f}",
                "Margin": "{:.1f}%",
            }
        ),
        width="stretch",
        hide_index=True,
    )

    heatmap, margin, product, channel = st.tabs(
        ["Regional Heatmap", "Revenue vs. Margin", "Product Trends", "Channel Mix"]
    )
    with heatmap:
        st.plotly_chart(regional_heatmap(data), width="stretch")
    with margin:
        st.plotly_chart(revenue_margin_chart(data), width="stretch")
    with product:
        st.plotly_chart(trend_chart(data, group="drug"), width="stretch")
    with channel:
        st.plotly_chart(channel_mix_chart(data), width="stretch")


def render_growth_opportunities(data) -> None:
    st.markdown('<h2 class="section-title">Growth Opportunities</h2>', unsafe_allow_html=True)
    st.markdown(
        '<div class="notice">Recommendations are explainable commercial decision-support signals and should be reviewed alongside operational and market context.</div>',
        unsafe_allow_html=True,
    )

    recommendations = build_investment_recommendations(data)
    st.subheader("Investment priorities")
    for index, row in recommendations.head(3).reset_index(drop=True).iterrows():
        priority_class = row["priority"].lower().replace(" ", "-")
        reasons = " • ".join(row["reasons"])
        st.markdown(
            f"""
            <div class="recommendation-card">
              <h4>{index + 1}. {row['drug']} — {row['region']}</h4>
              <p><span class="priority-{priority_class}">{row['priority']}</span>
                 &nbsp; Investment score: <strong>{row['score']:.0f}/100</strong></p>
              <p>{reasons}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    projection = forecast_revenue(data)
    forecast_tab, risk_tab, mix_tab = st.tabs(
        ["Revenue Projection", "Risk / Impact", "Investment Mix"]
    )
    with forecast_tab:
        st.plotly_chart(revenue_projection_chart(projection), width="stretch")
    with risk_tab:
        st.plotly_chart(revenue_margin_chart(data, show_risk=True), width="stretch")
    with mix_tab:
        st.plotly_chart(investment_mix_chart(recommendations), width="stretch")

    st.subheader("Recommendation details")
    export = recommendations.copy()
    export["reasons"] = export["reasons"].apply(lambda values: "; ".join(values))
    st.dataframe(export, width="stretch", hide_index=True)


def render_data_explorer(data) -> None:
    st.markdown('<h2 class="section-title">Data Explorer</h2>', unsafe_allow_html=True)
    st.write(f"{len(data):,} filtered records")
    st.dataframe(data, width="stretch", hide_index=True)
    st.download_button(
        "Download filtered data",
        data.to_csv(index=False).encode("utf-8"),
        file_name="filtered_pharma_sales.csv",
        mime="text/csv",
    )


def render_sidebar(source_data):
    with st.sidebar:
        st.title("Dashboard Controls")
        page = st.radio(
            "Page",
            [
                "Executive Overview",
                "Product & Regional Analysis",
                "Growth Opportunities",
                "Data Explorer",
            ],
        )
        st.divider()
        st.subheader("Filters")
        min_date = source_data["date"].min().date()
        max_date = source_data["date"].max().date()
        date_range = st.date_input(
            "Date range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
        )
        drugs = st.multiselect("Drug", sorted(source_data["drug"].unique()))
        regions = st.multiselect("Region", sorted(source_data["region"].unique()))
        channels = st.multiselect("Sales channel", sorted(source_data["channel"].unique()))
        st.caption("Leave a selection empty to include all values.")
    return page, date_range, drugs, regions, channels


def main() -> None:
    inject_styles()
    render_header()

    with st.sidebar:
        uploaded = st.file_uploader("Upload sales CSV", type=["csv"])
        st.download_button(
            "Download full sample CSV",
            sample_csv(),
            file_name="pharma_sales_sample.csv",
            mime="text/csv",
        )

    try:
        raw_data = prepare_sales_data(uploaded) if uploaded else load_sample_data()
    except ValueError as error:
        st.error(str(error))
        st.info("Required columns: " + ", ".join(EXPECTED_COLUMNS))
        st.stop()

    page, dates, drugs, regions, channels = render_sidebar(raw_data)
    if len(dates) != 2:
        st.warning("Choose a start and end date.")
        st.stop()

    data = apply_filters(raw_data, dates[0], dates[1], drugs, regions, channels)
    if data.empty:
        st.warning("No records match the selected filters.")
        st.stop()

    if uploaded is None:
        st.caption(
            f"Showing {len(raw_data):,} reproducible sample transactions for {DATA_YEARS[0]}–{DATA_YEARS[-1]}."
        )

    if page == "Executive Overview":
        render_executive_overview(data)
    elif page == "Product & Regional Analysis":
        render_product_analysis(data)
    elif page == "Growth Opportunities":
        render_growth_opportunities(data)
    else:
        render_data_explorer(data)


if __name__ == "__main__":
    main()
