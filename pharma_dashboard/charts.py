from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


NAVY = "#123f66"
TEAL = "#16a89b"
LIGHT_TEAL = "#70d1c7"
RED = "#d95c5c"
INK = "#17212b"
LABEL = "#34495a"
PALETTE = [NAVY, TEAL, LIGHT_TEAL, "#7b9db5", "#9bd7c8"]


def _style(figure: go.Figure, title: str) -> go.Figure:
    figure.update_layout(
        title=title,
        title_font=dict(size=20, color=INK),
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(family="Arial, sans-serif", size=13, color=LABEL),
        colorway=PALETTE,
        margin=dict(l=35, r=25, t=65, b=35),
        height=520,
        legend_title_text="",
        legend=dict(
            font=dict(color=INK, size=13),
            title_font=dict(color=INK, size=13),
        ),
        hoverlabel=dict(
            bgcolor="white",
            bordercolor="#c7d4dd",
            font=dict(color=INK, size=13),
        ),
    )
    figure.update_xaxes(
        showgrid=False,
        linecolor="#d9e3ea",
        tickfont=dict(color=LABEL, size=12),
        title_font=dict(color=INK, size=13),
    )
    figure.update_yaxes(
        gridcolor="#e8eef2",
        zeroline=False,
        tickfont=dict(color=LABEL, size=12),
        title_font=dict(color=INK, size=13),
    )
    figure.update_coloraxes(
        colorbar=dict(
            tickfont=dict(color=LABEL, size=12),
            title=dict(font=dict(color=INK, size=13)),
        )
    )
    figure.update_annotations(font=dict(color=INK))
    return figure


def trend_chart(data: pd.DataFrame, group: str | None = None) -> go.Figure:
    frame = data.assign(year=data["date"].dt.year)
    if group:
        grouped = frame.groupby(["year", group], as_index=False)["revenue"].sum()
        figure = px.line(grouped, x="year", y="revenue", color=group, markers=True)
        return _style(figure, "Revenue Trend by Product")

    grouped = frame.groupby("year", as_index=False).agg(
        Revenue=("revenue", "sum"), Net_Profit=("net_profit", "sum")
    )
    melted = grouped.melt("year", var_name="metric", value_name="amount")
    melted["metric"] = melted["metric"].str.replace("_", " ")
    figure = px.line(melted, x="year", y="amount", color="metric", markers=True)
    figure.update_traces(line=dict(width=4), marker=dict(size=9))
    figure.update_yaxes(tickprefix="$", tickformat="~s")
    return _style(figure, "Revenue and Net Profit — Five-Year Trend")


def sales_by_drug_chart(data: pd.DataFrame) -> go.Figure:
    grouped = data.groupby("drug", as_index=False)["revenue"].sum().sort_values("revenue")
    figure = px.bar(grouped, x="revenue", y="drug", orientation="h", color="revenue", color_continuous_scale=[LIGHT_TEAL, NAVY])
    figure.update_layout(coloraxis_showscale=False)
    figure.update_xaxes(tickprefix="$", tickformat="~s")
    return _style(figure, "Sales by Drug")


def regional_performance_chart(data: pd.DataFrame) -> go.Figure:
    grouped = data.groupby("region", as_index=False).agg(revenue=("revenue", "sum"), net_profit=("net_profit", "sum"))
    melted = grouped.melt("region", var_name="metric", value_name="amount")
    melted["metric"] = melted["metric"].str.replace("_", " ").str.title()
    figure = px.bar(melted, x="region", y="amount", color="metric", barmode="group")
    figure.update_yaxes(tickprefix="$", tickformat="~s")
    return _style(figure, "Regional Performance")


def profit_loss_chart(data: pd.DataFrame) -> go.Figure:
    frame = data.assign(year=data["date"].dt.year)
    grouped = frame.groupby("year", as_index=False).agg(
        Revenue=("revenue", "sum"),
        COGS=("cogs", "sum"),
        Marketing=("marketing_cost", "sum"),
        Distribution=("distribution_cost", "sum"),
        Operations=("operating_cost", "sum"),
        Net_Profit=("net_profit", "sum"),
    )
    figure = go.Figure()
    for column, color in zip(["COGS", "Marketing", "Distribution", "Operations"], ["#527d99", "#70b7ae", "#a6c9c4", "#c7d8df"]):
        figure.add_bar(x=grouped["year"], y=grouped[column], name=column, marker_color=color)
    figure.add_scatter(
        x=grouped["year"],
        y=grouped["Net_Profit"],
        name="Net Profit",
        mode="lines+markers",
        line=dict(color=TEAL, width=4),
    )
    figure.update_layout(barmode="stack")
    figure.update_yaxes(tickprefix="$", tickformat="~s")
    return _style(figure, "Profit & Loss Components")


def regional_heatmap(data: pd.DataFrame) -> go.Figure:
    frame = data.assign(year=data["date"].dt.year)
    table = frame.pivot_table(index="region", columns="year", values="revenue", aggfunc="sum")
    growth = table.pct_change(axis=1).fillna(0) * 100
    figure = px.imshow(
        growth,
        text_auto=".1f",
        aspect="auto",
        color_continuous_scale=["#edf7f5", LIGHT_TEAL, TEAL],
        labels=dict(color="YoY growth %"),
    )
    figure.update_xaxes(side="top")
    return _style(figure, "Regional Revenue Growth (% YoY)")


def revenue_margin_chart(data: pd.DataFrame, show_risk: bool = False) -> go.Figure:
    grouped = data.groupby("drug", as_index=False).agg(
        revenue=("revenue", "sum"),
        net_profit=("net_profit", "sum"),
        units=("units_sold", "sum"),
    )
    grouped["margin"] = grouped["net_profit"] / grouped["revenue"] * 100
    if show_risk:
        monthly = data.assign(month=data["date"].dt.to_period("M").astype(str)).groupby(["drug", "month"])["revenue"].sum().reset_index()
        volatility = monthly.groupby("drug")["revenue"].agg(lambda x: x.pct_change().std() * 100).rename("risk")
        grouped = grouped.merge(volatility, on="drug", how="left")
        figure = px.scatter(grouped, x="risk", y="revenue", size="revenue", color="drug", text="drug")
        figure.update_traces(textposition="top center", textfont=dict(color=INK, size=12))
        return _style(figure, "Risk / Impact Matrix")

    figure = px.scatter(grouped, x="revenue", y="margin", size="units", color="drug", text="drug")
    figure.update_traces(textposition="top center", textfont=dict(color=INK, size=12))
    figure.update_xaxes(tickprefix="$", tickformat="~s")
    figure.update_yaxes(ticksuffix="%")
    return _style(figure, "Revenue vs. Net Margin")


def channel_mix_chart(data: pd.DataFrame) -> go.Figure:
    grouped = data.groupby(["drug", "channel"], as_index=False)["revenue"].sum()
    figure = px.bar(grouped, x="drug", y="revenue", color="channel", barmode="stack")
    figure.update_yaxes(tickprefix="$", tickformat="~s")
    return _style(figure, "Sales Channel Mix")


def revenue_projection_chart(projection: pd.DataFrame) -> go.Figure:
    figure = go.Figure()
    figure.add_trace(
        go.Scatter(
            x=list(projection["year"]) + list(projection["year"][::-1]),
            y=list(projection["upper"]) + list(projection["lower"][::-1]),
            fill="toself",
            fillcolor="rgba(22,168,155,.18)",
            line=dict(color="rgba(255,255,255,0)"),
            name="Expected range",
        )
    )
    figure.add_bar(x=projection["year"], y=projection["forecast"], name="Forecast", marker_color=TEAL)
    figure.update_yaxes(tickprefix="$", tickformat="~s")
    return _style(figure, "Projected Revenue — Next Three Years")


def investment_mix_chart(recommendations: pd.DataFrame) -> go.Figure:
    top = recommendations.head(8).copy()
    top["opportunity"] = top["drug"] + " — " + top["region"]
    figure = px.bar(
        top.sort_values("score"),
        x="score",
        y="opportunity",
        orientation="h",
        color="priority",
        color_discrete_map={
            "High Priority": TEAL,
            "Medium Priority": "#e2a83b",
            "Monitor": "#98a7b3",
        },
    )
    figure.update_xaxes(range=[0, 100], title="Investment score")
    return _style(figure, "Recommended Investment Mix")
