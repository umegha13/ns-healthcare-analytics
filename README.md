# NS Healthcare — Sales & Growth Analytics

NS Healthcare helps make critical medicines accessible across markets. This Streamlit dashboard gives its commercial teams clear sales, profitability, regional performance, and growth insights for informed investment planning.

The application includes 69,120 deterministic sample transactions covering 2021–2025 and also accepts CSV uploads. The sample spans eight products, six regions, four sales channels, and multiple transactions per monthly commercial segment.

The prompts and design decisions used to create the project are recorded in [`docs/prompt-history.md`](docs/prompt-history.md).

## Run locally with uv

Install [uv](https://docs.astral.sh/uv/), clone the repository, and run:

```bash
uv sync
uv run streamlit run app.py
```

`uv sync` uses the checked-in `uv.lock` file to recreate the project environment with the resolved dependency versions.

Run the automated analytics checks with:

```bash
uv run pytest -q
```

## Run locally with pip

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

To include the automated test dependency:

```bash
pip install -r requirements-dev.txt
pytest -q
```

## Included screens

- Executive Overview: KPI cards and separate tabs for five-year trends, product sales, regional performance, and profit/loss.
- Product & Regional Analysis: product summary plus separate regional heatmap, revenue/margin, product trend, and channel tabs.
- Growth Opportunities: explainable opportunity ranking, three-year projection, risk/impact view, and investment mix.
- Data Explorer: filtered records and CSV download.
- Full sample dataset: downloadable from the dashboard sidebar.

## Upload schema

CSV uploads must include:

```text
date, drug, category, region, channel, units_sold, unit_price, revenue,
cogs, marketing_cost, distribution_cost, operating_cost
```

The app derives gross and net profit. Dates should use ISO format such as `2025-01-01`.

## Recommendation approach

The investment score combines revenue growth, net margin, revenue scale, and demand stability. The recommendations are transparent decision-support signals. They should be reviewed alongside manufacturing capacity, patent position, regulatory constraints, and supply availability before real investment decisions.
