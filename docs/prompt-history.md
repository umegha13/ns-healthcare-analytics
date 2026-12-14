# Prompt History

This document is a curated record of the prompts and decisions that produced the NS Healthcare Sales & Growth Analytics application. It intentionally omits tool output, temporary troubleshooting details, credentials, and other machine-specific information.

## Project identity

- Project name: `ns-healthcare-analytics`
- Application framework: Streamlit
- Visualization library: Plotly
- Supported Python version: Python 3.11
- Environment manager: uv
- Initial application commit: `dbfe738`

## 1. Initial application request

### Prompt

> Create a simple application for a pharmaceutical company that sells critical drugs. The application should accept sales data, create charts, show profit and loss over the last five years, and suggest where the company should invest to grow. Show a simple design and iterate on it before implementation. Identify any additional data required.

### Decisions

- Build the application with Streamlit.
- Treat the application as a commercial analytics tool, not a clinical or patient-care system.
- Support sales, cost, profit, regional, product, and channel analysis.
- Make investment suggestions explainable instead of presenting an opaque score.
- Avoid collecting patient-level or other sensitive medical data.
- Accept either historical company data or generated sample data during development.

### Proposed input fields

- Sale date
- Drug and product category
- Region or territory
- Sales channel
- Units sold
- Unit price and revenue
- Cost of goods sold
- Marketing cost
- Distribution cost
- Operating cost

## 2. Sample data and UI mockup

### Prompt

> Generated sample data is acceptable. Show how the UI screens would look using simple mocks.

### Design produced

Three primary screens were proposed:

1. **Executive Overview** — revenue, gross profit, net profit/loss, margin, five-year performance, product sales, and regional performance.
2. **Product & Regional Analysis** — product performance table, regional comparisons, revenue-versus-margin analysis, and channel mix.
3. **Growth Opportunities** — ranked recommendations, projected revenue, risk/impact analysis, and investment allocation.

### Visual direction

- Deep navy, teal, white, and light gray palette
- Green and red reserved for positive and negative metrics
- Sidebar filters for date, drug, region, and channel
- Commercial decision-support language
- Generic sample product names such as Cardiovex, Oncora, Neurofenix, and Immunara

## 3. Chart navigation revision

### Prompt

> Make each chart appear in a different tab.

### Resulting design decision

Summary information remains visible while charts are separated into tabs.

#### Executive Overview tabs

- Five-Year Trend
- Sales by Drug
- Regional Performance
- Profit & Loss

#### Product & Regional Analysis tabs

- Regional Heatmap
- Revenue vs. Margin
- Product Trends
- Channel Mix

#### Growth Opportunities tabs

- Revenue Projection
- Risk / Impact
- Investment Mix

## 4. Figma design request

### Prompt

> Continue the tabbed-chart change and provide the design using Figma.

### Outcome

The revised visual mockup was produced, but a cloud Figma file was not created because an accessible Figma browser session was unavailable. The tabbed design itself was retained as the implementation reference.

## 5. Streamlit implementation

### Prompt

> Start generating the code.

### Implementation decisions

- Generate deterministic sample monthly data for 2021–2025.
- Support CSV uploads using a documented schema.
- Derive gross profit and net profit from uploaded cost fields.
- Include global filters for date, product, region, and sales channel.
- Keep every chart in its own tab.
- Add a data explorer and CSV download.
- Forecast revenue for 2026–2028 using a simple linear trend and uncertainty range.
- Rank drug-region opportunities using growth, margin, revenue scale, and demand stability.
- Display human-readable reasons for every recommendation.

### Main files created

- `app.py` — Streamlit interface and navigation
- `pharma_dashboard/data.py` — sample data and upload schema
- `pharma_dashboard/analytics.py` — KPIs, filtering, recommendations, and forecasting
- `pharma_dashboard/charts.py` — Plotly chart construction
- `tests/test_analytics.py` — analytics verification
- `README.md` — setup, usage, and data schema

### Verification performed

- Generated 2,880 sample commercial records.
- Confirmed five complete years of data.
- Validated all 11 Plotly chart builders.
- Confirmed the Streamlit server returned HTTP 200.
- Passed all three automated analytics tests.

## 6. Git and reproducible environment setup

### Prompt

> Prepare the project for GitHub. Ignore files that should not be checked in and generate the uv files required to recreate the environment after cloning.

### Result

- Expanded `.gitignore` to exclude virtual environments, Python caches, test caches, coverage output, build artifacts, secrets, logs, temporary files, and local IDE settings.
- Added `.python-version` for Python 3.11.
- Added project metadata, runtime dependencies, and the development dependency group to `pyproject.toml`.
- Generated `uv.lock` for reproducible dependency installation.
- Retained `requirements.txt` and `requirements-dev.txt` as a pip-compatible alternative.
- Documented both uv and pip workflows in `README.md`.
- Verified `uv sync --locked`.
- Verified `uv run --locked pytest -q` with all tests passing.
- Initialized the local repository on the `main` branch.
- Created local commit `dbfe738` with message `Initial Streamlit pharma analytics app`.

No GitHub remote was configured or pushed during this work.

## 7. Sidebar radio-label correction

### Prompt

> Correct the text displayed next to the radio buttons under Dashboard Controls.

### Result

- Added explicit high-contrast text styling and full opacity for sidebar radio labels.
- Updated deprecated Streamlit responsive-width arguments to the current `width="stretch"` API.
- Confirmed all three analytics tests pass.
- Confirmed the Streamlit application test can read all four dashboard navigation labels.

## 8. Main heading and KPI contrast correction

### Prompt

> Correct the very light headings, KPI labels, and KPI values in the main view.

### Result

- Added explicit high-contrast navy styling for main section headings.
- Added dark, full-opacity styling for KPI labels and values.
- Preserved semantic green/red coloring for KPI changes.
- Confirmed all four KPI cards render and all automated tests pass.

## 9. Chart legend and label contrast correction

### Prompt

> Apply the same contrast correction to graph legends and labels.

### Result

- Added explicit dark colors for chart titles, legend text, axes, ticks, color bars, annotations, and hover labels.
- Added high-contrast plotted text for the revenue/margin and risk/impact charts.
- Added an automated test covering the contrast configuration of all 11 charts.

## 10. Growth opportunity subheading contrast correction

### Prompt

> Correct the light-colored investment-options and recommendation-details labels in Growth Opportunities.

### Result

- Added explicit high-contrast navy styling for main-view Streamlit subheadings.
- Applied full opacity and heavier font weight to improve readability.

## 11. Caption and chart-tab contrast correction

### Prompt

> Correct the remaining pale labels shown in the dashboard screenshot.

### Result

- Added explicit dark styling for main-view helper captions.
- Added accessible text colors for active, inactive, and hovered chart tabs.
- Changed the active-tab indicator from the inherited red theme color to the dashboard's teal accent.

## 12. Stronger inactive tabs and KPI calculation help

### Prompt

> Make inactive tabs darker and add informative calculation icons to the revenue and profitability KPIs.

### Result

- Applied dark text and text-fill colors to inactive tab buttons and every nested tab-label element.
- Added an explicit light Streamlit theme with dark text and teal controls so browser dark-mode preferences cannot fade labels.
- Added tooltip icons explaining the calculation and time scope of Revenue, Gross Profit, Net Profit/Loss, and Net Profit Margin.

## 13. NS Healthcare publication rebrand

### Prompt

> Prepare the application for publication by removing the development-data wording, renaming the company to NS Healthcare, and adding a short company introduction at the top.

### Result

- Rebranded the page title, application header, README, and project metadata as NS Healthcare.
- Added a two-sentence company introduction focused on critical-medicine access and commercial decision support.
- Replaced development-data terminology across the UI, documentation, code identifiers, and tests with sample-data terminology.
- Renamed the project package metadata to `ns-healthcare-analytics`.

## 14. Expanded sample dataset

### Prompt

> Create a bigger dataset.

### Result

- Expanded the generated dataset from 2,880 monthly segment records to 69,120 dated transactions.
- Increased coverage to eight products, six regions, and four sales channels.
- Added six transactions per monthly product-region-channel segment and unique NS Healthcare transaction IDs.
- Made the complete dataset downloadable from the sidebar.
- Updated automated tests to validate the larger dataset size and transaction-ID uniqueness.

## Reproducing the environment

After cloning the repository:

```bash
uv sync --locked
uv run pytest -q
uv run streamlit run app.py
```

## Reusable bootstrap prompt

The following condensed prompt can be used to reproduce a similar application:

> Build an NS Healthcare Streamlit commercial analytics dashboard using deterministic sample monthly sales data for five complete years. Support CSV uploads with date, product, category, region, channel, units, price, revenue, cost of goods, marketing cost, distribution cost, and operating cost. Calculate revenue, gross profit, net profit/loss, gross margin, net margin, and year-over-year growth. Create separate pages for an executive overview, product and regional analysis, explainable growth opportunities, and a data explorer. Put each chart in its own tab. Use Plotly and a navy/teal pharmaceutical visual theme. Rank drug-region investment opportunities using growth, margin, revenue scale, and stability, and explain the reasons for each ranking. Add a simple three-year revenue forecast, CSV downloads, automated analytics tests, a uv-managed Python 3.11 environment, a lockfile, GitHub-ready documentation, and a safe `.gitignore`. Do not use patient data or present the recommendations as medical advice.

## Maintaining this history

For future features, append an entry containing:

1. The prompt or business goal
2. Clarifications and assumptions
3. Design or implementation decisions
4. Files changed
5. Tests or verification performed
6. The resulting Git commit

Do not record passwords, API keys, patient information, confidential company data, private URLs, or secrets in this file.
