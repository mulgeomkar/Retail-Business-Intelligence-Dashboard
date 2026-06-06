import os
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
DATA_FILE = DATA_DIR / "sales_data.csv"


def make_sample_data(path: Path, n_rows: int = 1200, seed: int = 42) -> pd.DataFrame:
    """Create a realistic offline sales dataset."""
    rng = np.random.default_rng(seed)

    regions = ["North", "South", "East", "West"]
    region_states = {
        "North": ["Delhi", "Punjab", "Haryana", "Uttar Pradesh"],
        "South": ["Tamil Nadu", "Karnataka", "Kerala", "Telangana"],
        "East": ["West Bengal", "Odisha", "Bihar", "Jharkhand"],
        "West": ["Maharashtra", "Gujarat", "Rajasthan", "Goa"],
    }
    categories = {
        "Electronics": ["Phones", "Laptops", "Accessories", "Audio"],
        "Home": ["Furniture", "Kitchen", "Decor", "Storage"],
        "Fashion": ["Men", "Women", "Kids", "Footwear"],
        "Office": ["Stationery", "Printers", "Monitors", "Chairs"],
    }
    segments = ["Consumer", "Corporate", "Home Office"]
    channels = ["Online", "Offline"]

    start_date = pd.Timestamp("2023-01-01")
    end_date = pd.Timestamp("2025-06-30")
    date_range_days = (end_date - start_date).days

    records = []
    for i in range(1, n_rows + 1):
        order_date = start_date + pd.Timedelta(days=int(rng.integers(0, date_range_days + 1)))
        region = rng.choice(regions)
        state = rng.choice(region_states[region])
        category = rng.choice(list(categories.keys()), p=[0.32, 0.28, 0.22, 0.18])
        subcategory = rng.choice(categories[category])
        segment = rng.choice(segments, p=[0.58, 0.25, 0.17])
        channel = rng.choice(channels, p=[0.67, 0.33])

        quantity = int(rng.integers(1, 12))
        base_price_map = {
            "Electronics": (18000, 2500),
            "Home": (7000, 1600),
            "Fashion": (2500, 900),
            "Office": (6000, 1800),
        }
        mean_price, spread = base_price_map[category]
        unit_price = max(150, float(rng.normal(mean_price, spread)))
        discount = float(np.clip(rng.normal(0.12 if channel == "Online" else 0.08, 0.05), 0, 0.35))

        gross_sales = quantity * unit_price
        sales = gross_sales * (1 - discount)

        margin_map = {
            "Electronics": 0.14,
            "Home": 0.19,
            "Fashion": 0.28,
            "Office": 0.22,
        }
        profit = sales * margin_map[category] * float(np.clip(rng.normal(1.0, 0.15), 0.7, 1.35))
        if channel == "Offline":
            profit *= 0.95

        records.append(
            {
                "order_id": f"ORD-{i:05d}",
                "order_date": order_date.date().isoformat(),
                "region": region,
                "state": state,
                "category": category,
                "subcategory": subcategory,
                "segment": segment,
                "channel": channel,
                "quantity": quantity,
                "unit_price": round(unit_price, 2),
                "discount": round(discount, 3),
                "sales": round(sales, 2),
                "profit": round(profit, 2),
            }
        )

    df = pd.DataFrame(records)
    df.to_csv(path, index=False)
    return df


@st.cache_data
def load_data() -> pd.DataFrame:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not DATA_FILE.exists():
        return make_sample_data(DATA_FILE)

    df = pd.read_csv(DATA_FILE)
    df["order_date"] = pd.to_datetime(df["order_date"])
    return df


def apply_filters(df: pd.DataFrame) -> pd.DataFrame:
    st.sidebar.header("Filters")

    min_date = df["order_date"].min().date()
    max_date = df["order_date"].max().date()

    date_range = st.sidebar.date_input(
        "Order date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )

    selected_regions = st.sidebar.multiselect(
        "Region",
        options=sorted(df["region"].unique()),
        default=sorted(df["region"].unique()),
    )
    selected_categories = st.sidebar.multiselect(
        "Category",
        options=sorted(df["category"].unique()),
        default=sorted(df["category"].unique()),
    )
    selected_channels = st.sidebar.multiselect(
        "Channel",
        options=sorted(df["channel"].unique()),
        default=sorted(df["channel"].unique()),
    )

    filtered = df.copy()
    if isinstance(date_range, tuple) and len(date_range) == 2:
        filtered = filtered[
            (filtered["order_date"].dt.date >= date_range[0])
            & (filtered["order_date"].dt.date <= date_range[1])
        ]

    if selected_regions:
        filtered = filtered[filtered["region"].isin(selected_regions)]
    if selected_categories:
        filtered = filtered[filtered["category"].isin(selected_categories)]
    if selected_channels:
        filtered = filtered[filtered["channel"].isin(selected_channels)]

    return filtered


def metric_card(label: str, value: str, delta: str = ""):
    st.markdown(
        f"""
        <div style="
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
            padding: 18px 18px 14px 18px;
            border-radius: 18px;
            border: 1px solid rgba(255,255,255,0.08);
            box-shadow: 0 10px 30px rgba(15,23,42,0.18);
            min-height: 110px;
        ">
            <div style="color:#cbd5e1; font-size: 0.92rem; margin-bottom: 8px;">{label}</div>
            <div style="color:white; font-size: 1.8rem; font-weight: 700; line-height: 1.1;">{value}</div>
            <div style="color:#94a3b8; font-size: 0.85rem; margin-top: 10px;">{delta}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def main():
    st.set_page_config(
        page_title="Retail Analytics Dashboard",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.markdown(
        """
        <style>
        .block-container { padding-top: 1.1rem; padding-bottom: 2rem; }
        .stMetric { background: white; border-radius: 14px; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.title("Retail Analytics Dashboard")
    

    df = load_data()
    filtered = apply_filters(df)

    if filtered.empty:
        st.warning("No records match the selected filters.")
        return

    total_sales = filtered["sales"].sum()
    total_profit = filtered["profit"].sum()
    total_orders = filtered["order_id"].nunique()
    avg_order_value = filtered["sales"].mean()
    profit_margin = (total_profit / total_sales * 100) if total_sales else 0

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        metric_card("Total Sales", f"₹{total_sales:,.0f}", "Filtered dataset")
    with c2:
        metric_card("Total Profit", f"₹{total_profit:,.0f}", f"Margin: {profit_margin:.1f}%")
    with c3:
        metric_card("Orders", f"{total_orders:,}", "Unique orders")
    with c4:
        metric_card("Average Order Value", f"₹{avg_order_value:,.0f}", "Per order")
    with c5:
        top_region = filtered.groupby("region")["sales"].sum().idxmax()
        metric_card("Top Region", top_region, "Highest sales")

    st.divider()

    # Charts row 1
    left, right = st.columns([1.25, 1])
    with left:
        monthly = filtered.copy()
        monthly["month"] = monthly["order_date"].dt.to_period("M").dt.to_timestamp()
        monthly_sales = monthly.groupby("month", as_index=False)["sales"].sum()
        fig = px.line(
            monthly_sales,
            x="month",
            y="sales",
            markers=True,
            title="Monthly Sales Trend",
        )
        fig.update_layout(yaxis_title="Sales", xaxis_title="Month", hovermode="x unified")
        st.plotly_chart(fig, use_container_width=True)

    with right:
        cat_sales = filtered.groupby("category", as_index=False)["sales"].sum().sort_values("sales", ascending=True)
        fig = px.bar(cat_sales, x="sales", y="category", orientation="h", title="Sales by Category")
        fig.update_layout(xaxis_title="Sales", yaxis_title="Category")
        st.plotly_chart(fig, use_container_width=True)

    # Charts row 2
    left2, right2 = st.columns([1, 1.25])
    with left2:
        region_profit = filtered.groupby("region", as_index=False)["profit"].sum().sort_values("profit", ascending=True)
        fig = px.bar(region_profit, x="profit", y="region", orientation="h", title="Profit by Region")
        fig.update_layout(xaxis_title="Profit", yaxis_title="Region")
        st.plotly_chart(fig, use_container_width=True)

    with right2:
        sub_sales = filtered.groupby("subcategory", as_index=False)["sales"].sum().sort_values("sales", ascending=False).head(10)
        fig = px.bar(sub_sales, x="subcategory", y="sales", title="Top 10 Subcategories")
        fig.update_layout(xaxis_title="Subcategory", yaxis_title="Sales")
        st.plotly_chart(fig, use_container_width=True)

    # Chart row 3
    left3, right3 = st.columns([1, 1])
    with left3:
        segment_sales = filtered.groupby("segment", as_index=False)["sales"].sum()
        fig = px.pie(segment_sales, names="segment", values="sales", title="Sales by Customer Segment")
        st.plotly_chart(fig, use_container_width=True)

    with right3:
        channel_sales = filtered.groupby("channel", as_index=False)["sales"].sum()
        fig = px.treemap(channel_sales, path=["channel"], values="sales", title="Sales by Channel")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Filtered Records")
    show_cols = [
        "order_id", "order_date", "region", "state", "category", "subcategory",
        "segment", "channel", "quantity", "unit_price", "discount", "sales", "profit"
    ]
    st.dataframe(filtered[show_cols].sort_values("order_date", ascending=False), use_container_width=True, height=420)

    csv = filtered.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download filtered data as CSV",
        data=csv,
        file_name="filtered_sales_data.csv",
        mime="text/csv",
    )

    with st.expander("Project notes"):
        st.markdown(
            """
            **What this project demonstrates**
            - Data loading and cleaning
            - KPI calculation
            - Filtering and slicing
            - Interactive visualizations
            - Exporting analytics output

            **How to improve it**
            - Add more datasets
            - Connect a database later
            - Add forecasting
            - Add a second dashboard page
            """
        )


if __name__ == "__main__":
    main()
