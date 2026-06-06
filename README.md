# Retail Analytics Dashboard

A fully runnable offline data analytics project with interactive visualizations.

## Features
- Local synthetic sales dataset
- Sidebar filters for date, region, category, and channel
- KPI cards for sales, profit, orders, AOV, and top region
- Interactive charts with Plotly
- Table view and CSV download
- No API keys, no LLMs, no external services

## Run it
```bash
pip install -r requirements.txt
streamlit run app.py
```

If `data/sales_data.csv` does not exist, the app will generate it automatically on first run.

## Project structure
- `app.py` — main dashboard
- `data/sales_data.csv` — local dataset
- `requirements.txt` — dependencies
- `README.md` — instructions

## Ideas for your resume
- Built an interactive retail analytics dashboard in Streamlit
- Performed KPI analysis and visualization on sales data
- Implemented dynamic filtering and CSV export
