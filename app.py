"""
Inventory Management Dashboard
Streamlit + Plotly app covering stock levels, low stock alerts,
category analysis, supplier analysis, and inventory valuation.
"""

import os
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------
# Page config
# ---------------------------------------------------------
st.set_page_config(
    page_title="Inventory Management Dashboard",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_PATH = "data/inventory.csv"


# ---------------------------------------------------------
# Data loading
# ---------------------------------------------------------
@st.cache_data
def load_data(path):
    df = pd.read_csv(path, parse_dates=["Last_Restock_Date"])
    return df


if not os.path.exists(DATA_PATH):
    st.error(
        f"Data file not found at `{DATA_PATH}`. "
        "Run `python generate_data.py` first to create sample data."
    )
    st.stop()

df = load_data(DATA_PATH)

# ---------------------------------------------------------
# Sidebar filters
# ---------------------------------------------------------
st.sidebar.title("📦 Filters")

categories = sorted(df["Category"].unique())
selected_categories = st.sidebar.multiselect(
    "Category", options=categories, default=categories
)

suppliers = sorted(df["Supplier"].unique())
selected_suppliers = st.sidebar.multiselect(
    "Supplier", options=suppliers, default=suppliers
)

warehouses = sorted(df["Warehouse"].unique())
selected_warehouses = st.sidebar.multiselect(
    "Warehouse", options=warehouses, default=warehouses
)

status_options = ["Out of Stock", "Critical", "Low", "Healthy"]
selected_status = st.sidebar.multiselect(
    "Stock Status", options=status_options, default=status_options
)

search_term = st.sidebar.text_input("Search Product or SKU", "")

st.sidebar.markdown("---")
st.sidebar.caption(
    "Data refreshes from `data/inventory.csv`. "
    "Re-run `generate_data.py` to reshuffle sample data."
)

# Apply filters
filtered = df[
    df["Category"].isin(selected_categories)
    & df["Supplier"].isin(selected_suppliers)
    & df["Warehouse"].isin(selected_warehouses)
    & df["Stock_Status"].isin(selected_status)
]

if search_term:
    term = search_term.lower()
    filtered = filtered[
        filtered["Product"].str.lower().str.contains(term)
        | filtered["SKU"].str.lower().str.contains(term)
    ]

if filtered.empty:
    st.warning("No records match the selected filters. Adjust filters in the sidebar.")
    st.stop()

# ---------------------------------------------------------
# Header + KPIs
# ---------------------------------------------------------
st.title("📦 Inventory Management Dashboard")
st.caption("Stock levels, low stock alerts, category & supplier analysis, and inventory valuation")

total_skus = filtered["SKU"].nunique()
total_units = int(filtered["Quantity_In_Stock"].sum())
total_value = filtered["Inventory_Value"].sum()
total_potential_revenue = filtered["Potential_Revenue"].sum()
low_stock_count = filtered[filtered["Stock_Status"].isin(["Low", "Critical"])].shape[0]
out_of_stock_count = filtered[filtered["Stock_Status"] == "Out of Stock"].shape[0]

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total SKUs", f"{total_skus:,}")
k2.metric("Units in Stock", f"{total_units:,}")
k3.metric("Inventory Value", f"${total_value:,.0f}")
k4.metric("Potential Revenue", f"${total_potential_revenue:,.0f}")
k5.metric("Low / Critical Alerts", f"{low_stock_count:,}", delta=f"{out_of_stock_count} out of stock",
          delta_color="inverse")

st.markdown("---")

# ---------------------------------------------------------
# Tabs
# ---------------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "📊 Stock Levels",
        "🚨 Low Stock Alerts",
        "🗂️ Category Analysis",
        "🚚 Supplier Analysis",
        "💰 Inventory Valuation",
    ]
)

# ---------------------------------------------------------
# TAB 1 - Stock Levels
# ---------------------------------------------------------
with tab1:
    st.subheader("Stock Levels Overview")

    col1, col2 = st.columns([2, 1])

    with col1:
        by_product = (
            filtered.groupby("Product", as_index=False)["Quantity_In_Stock"]
            .sum()
            .sort_values("Quantity_In_Stock", ascending=False)
            .head(20)
        )
        fig = px.bar(
            by_product,
            x="Quantity_In_Stock",
            y="Product",
            orientation="h",
            title="Top 20 Products by Quantity in Stock",
            color="Quantity_In_Stock",
            color_continuous_scale="Blues",
        )
        fig.update_layout(yaxis={"categoryorder": "total ascending"}, height=560)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        status_counts = filtered["Stock_Status"].value_counts().reset_index()
        status_counts.columns = ["Stock_Status", "Count"]
        color_map = {
            "Healthy": "#2ecc71",
            "Low": "#f1c40f",
            "Critical": "#e67e22",
            "Out of Stock": "#e74c3c",
        }
        fig2 = px.pie(
            status_counts,
            names="Stock_Status",
            values="Count",
            title="Stock Status Distribution",
            color="Stock_Status",
            color_discrete_map=color_map,
            hole=0.45,
        )
        fig2.update_layout(height=560)
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("#### Stock by Warehouse")
    wh_stock = (
        filtered.groupby("Warehouse", as_index=False)["Quantity_In_Stock"]
        .sum()
        .sort_values("Quantity_In_Stock", ascending=False)
    )
    fig3 = px.bar(
        wh_stock,
        x="Warehouse",
        y="Quantity_In_Stock",
        title="Total Units in Stock by Warehouse",
        color="Warehouse",
    )
    st.plotly_chart(fig3, use_container_width=True)

    with st.expander("View raw stock data"):
        st.dataframe(
            filtered[
                [
                    "SKU", "Product", "Category", "Warehouse", "Quantity_In_Stock",
                    "Reorder_Point", "Stock_Status", "Last_Restock_Date",
                ]
            ].sort_values("Quantity_In_Stock"),
            use_container_width=True,
            hide_index=True,
        )

# ---------------------------------------------------------
# TAB 2 - Low Stock Alerts
# ---------------------------------------------------------
with tab2:
    st.subheader("Low Stock Alerts")

    alerts = filtered[filtered["Stock_Status"].isin(["Out of Stock", "Critical", "Low"])].copy()
    alerts["Units_Below_Reorder"] = alerts["Reorder_Point"] - alerts["Quantity_In_Stock"]
    alerts = alerts.sort_values(["Stock_Status", "Units_Below_Reorder"], ascending=[True, False])

    if alerts.empty:
        st.success("No low stock or out-of-stock items in the current filter selection. ✅")
    else:
        a1, a2, a3 = st.columns(3)
        a1.metric("Out of Stock", f"{(alerts['Stock_Status'] == 'Out of Stock').sum()}")
        a2.metric("Critical", f"{(alerts['Stock_Status'] == 'Critical').sum()}")
        a3.metric("Low", f"{(alerts['Stock_Status'] == 'Low').sum()}")

        st.markdown("#### Items Requiring Attention")

        def highlight_status(val):
            colors = {
                "Out of Stock": "background-color: #f8d7da",
                "Critical": "background-color: #fde2c8",
                "Low": "background-color: #fff3cd",
            }
            return colors.get(val, "")

        display_cols = [
            "SKU", "Product", "Category", "Supplier", "Warehouse",
            "Quantity_In_Stock", "Reorder_Point", "Units_Below_Reorder",
            "Lead_Time_Days", "Stock_Status",
        ]
        styled = alerts[display_cols].style.applymap(highlight_status, subset=["Stock_Status"])
        st.dataframe(styled, use_container_width=True, hide_index=True)

        st.markdown("#### Reorder Urgency (by Lead Time vs Shortfall)")
        fig4 = px.scatter(
            alerts,
            x="Lead_Time_Days",
            y="Units_Below_Reorder",
            size="Units_Below_Reorder",
            color="Stock_Status",
            color_discrete_map={
                "Out of Stock": "#e74c3c",
                "Critical": "#e67e22",
                "Low": "#f1c40f",
            },
            hover_data=["Product", "Supplier"],
            title="Longer lead time + bigger shortfall = higher priority reorder",
        )
        st.plotly_chart(fig4, use_container_width=True)

        csv_alerts = alerts[display_cols].to_csv(index=False).encode("utf-8")
        st.download_button(
            "⬇️ Download Low Stock Report (CSV)",
            data=csv_alerts,
            file_name="low_stock_alerts.csv",
            mime="text/csv",
        )

# ---------------------------------------------------------
# TAB 3 - Category Analysis
# ---------------------------------------------------------
with tab3:
    st.subheader("Category Analysis")

    cat_summary = (
        filtered.groupby("Category", as_index=False)
        .agg(
            SKUs=("SKU", "nunique"),
            Units_In_Stock=("Quantity_In_Stock", "sum"),
            Inventory_Value=("Inventory_Value", "sum"),
            Monthly_Units_Sold=("Monthly_Units_Sold", "sum"),
        )
        .sort_values("Inventory_Value", ascending=False)
    )

    col1, col2 = st.columns(2)
    with col1:
        fig5 = px.bar(
            cat_summary,
            x="Category",
            y="Inventory_Value",
            title="Inventory Value by Category",
            color="Category",
            text_auto=".2s",
        )
        st.plotly_chart(fig5, use_container_width=True)

    with col2:
        fig6 = px.treemap(
            filtered,
            path=["Category", "Product"],
            values="Inventory_Value",
            title="Inventory Value Breakdown (Category → Product)",
            color="Category",
        )
        st.plotly_chart(fig6, use_container_width=True)

    st.markdown("#### Turnover Signal: Stock on Hand vs Monthly Sales")
    turnover = cat_summary.copy()
    turnover["Months_of_Cover"] = np.where(
        turnover["Monthly_Units_Sold"] > 0,
        (turnover["Units_In_Stock"] / turnover["Monthly_Units_Sold"]).round(1),
        np.nan,
    )
    fig7 = go.Figure()
    fig7.add_trace(go.Bar(name="Units in Stock", x=turnover["Category"], y=turnover["Units_In_Stock"]))
    fig7.add_trace(go.Bar(name="Monthly Units Sold", x=turnover["Category"], y=turnover["Monthly_Units_Sold"]))
    fig7.update_layout(barmode="group", title="Stock on Hand vs Monthly Units Sold by Category")
    st.plotly_chart(fig7, use_container_width=True)

    st.dataframe(
        turnover.rename(columns={"Months_of_Cover": "Months of Cover (approx.)"}),
        use_container_width=True,
        hide_index=True,
    )

# ---------------------------------------------------------
# TAB 4 - Supplier Analysis
# ---------------------------------------------------------
with tab4:
    st.subheader("Supplier Analysis")

    sup_summary = (
        filtered.groupby("Supplier", as_index=False)
        .agg(
            SKUs=("SKU", "nunique"),
            Units_Supplied=("Quantity_In_Stock", "sum"),
            Inventory_Value=("Inventory_Value", "sum"),
            Avg_Lead_Time=("Lead_Time_Days", "mean"),
            Low_Stock_Items=("Stock_Status", lambda s: s.isin(["Low", "Critical", "Out of Stock"]).sum()),
        )
        .sort_values("Inventory_Value", ascending=False)
    )
    sup_summary["Avg_Lead_Time"] = sup_summary["Avg_Lead_Time"].round(1)

    col1, col2 = st.columns(2)
    with col1:
        fig8 = px.bar(
            sup_summary,
            x="Supplier",
            y="Inventory_Value",
            title="Inventory Value by Supplier",
            color="Avg_Lead_Time",
            color_continuous_scale="OrRd",
        )
        fig8.update_layout(xaxis_tickangle=-30)
        st.plotly_chart(fig8, use_container_width=True)

    with col2:
        fig9 = px.scatter(
            sup_summary,
            x="Avg_Lead_Time",
            y="Low_Stock_Items",
            size="Units_Supplied",
            color="Supplier",
            title="Supplier Reliability: Lead Time vs Low Stock Incidents",
            labels={"Avg_Lead_Time": "Avg Lead Time (days)", "Low_Stock_Items": "Low/Critical/OOS Items"},
        )
        st.plotly_chart(fig9, use_container_width=True)

    st.markdown("#### Supplier Summary Table")
    st.dataframe(
        sup_summary.style.background_gradient(subset=["Low_Stock_Items"], cmap="Reds"),
        use_container_width=True,
        hide_index=True,
    )

# ---------------------------------------------------------
# TAB 5 - Inventory Valuation
# ---------------------------------------------------------
with tab5:
    st.subheader("Inventory Valuation")

    v1, v2, v3 = st.columns(3)
    v1.metric("Total Inventory Value (Cost)", f"${total_value:,.0f}")
    v2.metric("Potential Revenue (at Sale Price)", f"${total_potential_revenue:,.0f}")
    margin = total_potential_revenue - total_value
    margin_pct = (margin / total_potential_revenue * 100) if total_potential_revenue else 0
    v3.metric("Potential Margin", f"${margin:,.0f}", delta=f"{margin_pct:.1f}% margin")

    col1, col2 = st.columns(2)
    with col1:
        val_by_cat = (
            filtered.groupby("Category", as_index=False)
            .agg(Cost_Value=("Inventory_Value", "sum"), Revenue_Value=("Potential_Revenue", "sum"))
            .sort_values("Cost_Value", ascending=False)
        )
        fig10 = go.Figure()
        fig10.add_trace(go.Bar(name="Cost Value", x=val_by_cat["Category"], y=val_by_cat["Cost_Value"]))
        fig10.add_trace(go.Bar(name="Potential Revenue", x=val_by_cat["Category"], y=val_by_cat["Revenue_Value"]))
        fig10.update_layout(barmode="group", title="Cost Value vs Potential Revenue by Category")
        st.plotly_chart(fig10, use_container_width=True)

    with col2:
        top_value_products = (
            filtered.groupby("Product", as_index=False)["Inventory_Value"]
            .sum()
            .sort_values("Inventory_Value", ascending=False)
            .head(10)
        )
        fig11 = px.bar(
            top_value_products,
            x="Inventory_Value",
            y="Product",
            orientation="h",
            title="Top 10 Products by Inventory Value",
            color="Inventory_Value",
            color_continuous_scale="Greens",
        )
        fig11.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig11, use_container_width=True)

    st.markdown("#### Valuation by Warehouse")
    val_by_wh = (
        filtered.groupby("Warehouse", as_index=False)["Inventory_Value"]
        .sum()
        .sort_values("Inventory_Value", ascending=False)
    )
    fig12 = px.pie(val_by_wh, names="Warehouse", values="Inventory_Value", title="Inventory Value Share by Warehouse")
    st.plotly_chart(fig12, use_container_width=True)

    with st.expander("View full valuation table"):
        st.dataframe(
            filtered[
                [
                    "SKU", "Product", "Category", "Warehouse", "Quantity_In_Stock",
                    "Unit_Cost", "Unit_Price", "Inventory_Value", "Potential_Revenue",
                ]
            ].sort_values("Inventory_Value", ascending=False),
            use_container_width=True,
            hide_index=True,
        )

    csv_valuation = filtered.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Download Full Inventory Data (CSV)",
        data=csv_valuation,
        file_name="inventory_valuation_full.csv",
        mime="text/csv",
    )

st.markdown("---")
st.caption("Built with Streamlit + Plotly · Sample data is synthetic and generated by generate_data.py")
