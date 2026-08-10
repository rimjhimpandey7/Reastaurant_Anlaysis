# =============================================================================
# utils.py  ·  Restaurant Order Record and Analysis System
# Helper utilities, custom styling, Plotly charts, validation, and export tools
# =============================================================================

import io
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from typing import Tuple, Optional, Dict, Any


# ─────────────────────────────────────────────────────────────────────────────
# CUSTOM STYLING (CSS)
# ─────────────────────────────────────────────────────────────────────────────

def apply_custom_css():
    """
    Injects custom modern CSS into Streamlit app for sleek UI design.
    """
    custom_css = """
    <style>
    /* Main Background & Font Styling */
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    /* Metric Card Styling */
    .metric-card {
        background: linear-gradient(135deg, rgba(255,255,255,0.05) 0%, rgba(255,255,255,0.02) 100%);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 20px 24px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.2);
        backdrop-filter: blur(8px);
        margin-bottom: 16px;
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-2px);
        border-color: rgba(255, 107, 107, 0.4);
    }

    .metric-label {
        font-size: 0.85rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #8E9BAE;
        margin-bottom: 6px;
    }

    .metric-value {
        font-size: 1.8rem;
        font-weight: 800;
        color: #F8FAFC;
        line-height: 1.2;
    }

    .metric-sub {
        font-size: 0.8rem;
        color: #10B981;
        margin-top: 4px;
        font-weight: 500;
    }

    /* Header Banner Styling */
    .dashboard-header {
        background: linear-gradient(135deg, #1E293B 0%, #0F172A 100%);
        border-radius: 18px;
        padding: 28px 32px;
        border: 1px solid rgba(255, 255, 255, 0.08);
        margin-bottom: 24px;
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.3);
    }

    .dashboard-title {
        font-size: 2.2rem;
        font-weight: 800;
        background: linear-gradient(90deg, #FF6B6B 0%, #FF8E53 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 6px;
    }

    .dashboard-subtitle {
        color: #94A3B8;
        font-size: 1.0rem;
        font-weight: 400;
    }

    /* Form Container */
    .form-container {
        background: #1E293B;
        border-radius: 16px;
        padding: 24px;
        border: 1px solid rgba(255, 255, 255, 0.08);
    }

    /* Status Badges */
    .badge-dinein {
        background-color: #3B82F6;
        color: white;
        padding: 4px 10px;
        border-radius: 12px;
        font-size: 0.75rem;
        font-weight: 600;
    }

    .badge-takeaway {
        background-color: #F59E0B;
        color: white;
        padding: 4px 10px;
        border-radius: 12px;
        font-size: 0.75rem;
        font-weight: 600;
    }

    .badge-delivery {
        background-color: #10B981;
        color: white;
        padding: 4px 10px;
        border-radius: 12px;
        font-size: 0.75rem;
        font-weight: 600;
    }

    /* Hide default Streamlit padding at top */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
    }
    </style>
    """
    st.markdown(custom_css, unsafe_allow_html=True)


def render_metric_card(label: str, value: str, subtext: str = "", color: str = "#FF6B6B"):
    """
    Renders a custom HTML glassmorphic metric card.
    """
    html_code = f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value" style="color: {color};">{value}</div>
        {'<div class="metric-sub">' + subtext + '</div>' if subtext else ''}
    </div>
    """
    st.markdown(html_code, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# INPUT VALIDATION
# ─────────────────────────────────────────────────────────────────────────────

def validate_order_input(
    customer_name: str,
    food_item: str,
    category: str,
    quantity: int,
    unit_price: float
) -> Tuple[bool, Optional[str]]:
    """
    Validates form input fields for adding or updating an order.
    Returns (is_valid, error_message).
    """
    if not customer_name or not customer_name.strip():
        return False, "Customer Name cannot be empty."

    if not food_item or not food_item.strip():
        return False, "Food Item cannot be empty."

    if not category or category == "Select Category":
        return False, "Please select a valid Category."

    try:
        qty = int(quantity)
        if qty <= 0:
            return False, "Quantity must be greater than zero (1 or more)."
    except (ValueError, TypeError):
        return False, "Quantity must be a valid whole number."

    try:
        price = float(unit_price)
        if price <= 0:
            return False, "Price Per Item must be greater than zero."
    except (ValueError, TypeError):
        return False, "Price Per Item must be a valid positive number."

    return True, None


# ─────────────────────────────────────────────────────────────────────────────
# INTERACTIVE PLOTLY CHART GENERATORS
# ─────────────────────────────────────────────────────────────────────────────

def create_revenue_trend_chart(daily_df: pd.DataFrame) -> go.Figure:
    """
    Creates an interactive Line / Area chart for Daily Revenue Trend.
    """
    if daily_df is None or daily_df.empty:
        fig = go.Figure()
        fig.add_annotation(text="No revenue data available", showarrow=False, font=dict(size=16))
        return fig

    fig = px.area(
        daily_df,
        x="Date",
        y="Total Revenue",
        title="<b>Daily Revenue Trend (₹)</b>",
        labels={"Total Revenue": "Revenue (₹)", "Date": "Date"},
        color_discrete_sequence=["#FF6B6B"]
    )
    
    fig.update_traces(mode="lines+markers", fillcolor="rgba(255, 107, 107, 0.2)", marker=dict(size=6))
    fig.update_layout(
        template="plotly_dark",
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Plus Jakarta Sans, sans-serif"),
        margin=dict(l=20, r=20, t=50, b=20),
        height=380,
        hovermode="x unified"
    )
    return fig


def create_category_pie_chart(cat_df: pd.DataFrame) -> go.Figure:
    """
    Creates an interactive Donut chart for Category Wise Revenue.
    """
    if cat_df is None or cat_df.empty:
        fig = go.Figure()
        fig.add_annotation(text="No category data available", showarrow=False, font=dict(size=16))
        return fig

    fig = px.pie(
        cat_df,
        names="Category",
        values="Total Revenue",
        title="<b>Revenue by Category</b>",
        hole=0.45,
        color_discrete_sequence=px.colors.qualitative.Pastel
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent+label",
        hoverinfo="label+value+percent",
        marker=dict(line=dict(color="#0F172A", width=2))
    )

    fig.update_layout(
        template="plotly_dark",
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Plus Jakarta Sans, sans-serif"),
        margin=dict(l=20, r=20, t=50, b=20),
        height=380,
        showlegend=True
    )
    return fig


def create_top_items_bar_chart(items_df: pd.DataFrame) -> go.Figure:
    """
    Creates a Horizontal Bar chart for Top Selling Items.
    """
    if items_df is None or items_df.empty:
        fig = go.Figure()
        fig.add_annotation(text="No item data available", showarrow=False, font=dict(size=16))
        return fig

    # Sort for ascending order so top item appears at top of horizontal bar
    df_sorted = items_df.sort_values(by="Quantity Sold", ascending=True)

    fig = px.bar(
        df_sorted,
        x="Quantity Sold",
        y="Food Item",
        color="Total Revenue",
        orientation="h",
        title="<b>Top Selling Food Items (Units Sold)</b>",
        labels={"Quantity Sold": "Units Sold", "Food Item": "Food Item", "Total Revenue": "Revenue (₹)"},
        color_continuous_scale="Plasma"
    )

    fig.update_layout(
        template="plotly_dark",
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Plus Jakarta Sans, sans-serif"),
        margin=dict(l=20, r=20, t=50, b=20),
        height=400
    )
    return fig


def create_monthly_revenue_chart(monthly_df: pd.DataFrame) -> go.Figure:
    """
    Creates a Vertical Bar chart for Monthly Revenue comparison.
    """
    if monthly_df is None or monthly_df.empty:
        fig = go.Figure()
        fig.add_annotation(text="No monthly data available", showarrow=False, font=dict(size=16))
        return fig

    fig = px.bar(
        monthly_df,
        x="Month",
        y="Total Revenue",
        text="Total Revenue",
        title="<b>Monthly Revenue Comparison (₹)</b>",
        labels={"Total Revenue": "Revenue (₹)", "Month": "Month"},
        color_discrete_sequence=["#3B82F6"]
    )

    fig.update_traces(texttemplate='₹%{text:,.0f}', textposition='outside')
    fig.update_layout(
        template="plotly_dark",
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Plus Jakarta Sans, sans-serif"),
        margin=dict(l=20, r=20, t=50, b=20),
        height=380
    )
    return fig


def create_payment_order_type_charts(df: pd.DataFrame) -> Tuple[go.Figure, go.Figure]:
    """
    Creates Donut charts for Payment Mode and Order Type distribution.
    """
    if df is None or df.empty:
        fig_empty = go.Figure()
        fig_empty.add_annotation(text="No data", showarrow=False)
        return fig_empty, fig_empty

    # Order Type Chart
    ot_counts = df["Order_Type"].value_counts().reset_index()
    ot_counts.columns = ["Order_Type", "Count"]
    fig_ot = px.pie(
        ot_counts,
        names="Order_Type",
        values="Count",
        title="<b>Orders by Order Type</b>",
        hole=0.4,
        color_discrete_sequence=["#3B82F6", "#F59E0B", "#10B981"]
    )
    fig_ot.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", height=320)

    # Payment Mode Chart
    pm_counts = df["Payment_Mode"].value_counts().reset_index()
    pm_counts.columns = ["Payment_Mode", "Count"]
    fig_pm = px.pie(
        pm_counts,
        names="Payment_Mode",
        values="Count",
        title="<b>Orders by Payment Mode</b>",
        hole=0.4,
        color_discrete_sequence=["#8B5CF6", "#EC4899", "#10B981"]
    )
    fig_pm.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", height=320)

    return fig_ot, fig_pm


# ─────────────────────────────────────────────────────────────────────────────
# EXPORT HELPERS (CSV / EXCEL)
# ─────────────────────────────────────────────────────────────────────────────

def export_to_csv(df: pd.DataFrame) -> bytes:
    """
    Converts DataFrame into UTF-8 encoded CSV bytes.
    """
    if df is None or df.empty:
        return b""
    return df.to_csv(index=False).encode("utf-8")


def export_to_excel(df: pd.DataFrame, sheet_name: str = "Orders Report") -> bytes:
    """
    Converts DataFrame into formatted Excel binary (.xlsx) in memory using BytesIO.
    """
    output = io.BytesIO()
    if df is None or df.empty:
        return b""

    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        df.to_excel(writer, sheet_name=sheet_name, index=False)
        workbook = writer.book
        worksheet = writer.sheets[sheet_name]

        # Add clean header formatting
        header_format = workbook.add_format({
            "bold": True,
            "text_wrap": True,
            "valign": "top",
            "fg_color": "#1E293B",
            "font_color": "#FFFFFF",
            "border": 1
        })

        for col_num, value in enumerate(df.columns.values):
            worksheet.write(0, col_num, value, header_format)
            # Auto fit column widths safely
            col_series = df[value].dropna().astype(str)
            max_val_len = int(col_series.map(len).max()) if not col_series.empty else 0
            max_len = max(max_val_len, len(str(value))) + 4
            worksheet.set_column(col_num, col_num, max_len)

    return output.getvalue()
