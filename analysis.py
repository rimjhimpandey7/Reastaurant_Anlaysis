# =============================================================================
# analysis.py  ·  Restaurant Order Record and Analysis System
# Analytics engine powered by Pandas for calculating metrics & reports
# =============================================================================

import pandas as pd
import numpy as np
from datetime import date, datetime
from typing import Dict, Any, Tuple, Optional


def calculate_kpis(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Calculates primary key performance indicators (KPIs) from orders DataFrame.
    """
    if df is None or df.empty:
        return {
            "total_revenue": 0.0,
            "total_orders": 0,
            "avg_order_value": 0.0,
            "highest_selling_item": "N/A",
            "lowest_selling_item": "N/A",
            "highest_revenue_item": "N/A",
            "total_items_sold": 0
        }

    # Revenue & Counts
    total_revenue = float(df["Total_Amount"].sum())
    total_orders = int(df["Order_ID"].nunique()) if "Order_ID" in df.columns else len(df)
    avg_order_value = round(total_revenue / total_orders, 2) if total_orders > 0 else 0.0
    total_items_sold = int(df["Quantity"].sum())

    # Item Aggregations
    item_stats = df.groupby("Food_Item").agg(
        total_qty=("Quantity", "sum"),
        total_rev=("Total_Amount", "sum")
    ).reset_index()

    if not item_stats.empty:
        # Highest Selling by Quantity
        top_qty_idx = item_stats["total_qty"].idxmax()
        highest_selling_item = f"{item_stats.loc[top_qty_idx, 'Food_Item']} ({int(item_stats.loc[top_qty_idx, 'total_qty'])} units)"

        # Lowest Selling by Quantity
        low_qty_idx = item_stats["total_qty"].idxmin()
        lowest_selling_item = f"{item_stats.loc[low_qty_idx, 'Food_Item']} ({int(item_stats.loc[low_qty_idx, 'total_qty'])} units)"

        # Highest Revenue Item
        top_rev_idx = item_stats["total_rev"].idxmax()
        highest_revenue_item = f"{item_stats.loc[top_rev_idx, 'Food_Item']} (₹{item_stats.loc[top_rev_idx, 'total_rev']:,.2f})"
    else:
        highest_selling_item = "N/A"
        lowest_selling_item = "N/A"
        highest_revenue_item = "N/A"

    return {
        "total_revenue": total_revenue,
        "total_orders": total_orders,
        "avg_order_value": avg_order_value,
        "highest_selling_item": highest_selling_item,
        "lowest_selling_item": lowest_selling_item,
        "highest_revenue_item": highest_revenue_item,
        "total_items_sold": total_items_sold
    }


def get_today_metrics(df: pd.DataFrame, target_date: Optional[date] = None) -> Dict[str, Any]:
    """
    Calculates today's orders and revenue metrics.
    """
    if df is None or df.empty:
        return {"today_revenue": 0.0, "today_orders": 0, "today_items_sold": 0}

    check_date = target_date if target_date else date.today()

    # Convert Date column to python date objects for comparison
    df_copy = df.copy()
    df_copy["Date_Obj"] = pd.to_datetime(df_copy["Date"]).dt.date

    today_df = df_copy[df_copy["Date_Obj"] == check_date]

    if today_df.empty:
        return {"today_revenue": 0.0, "today_orders": 0, "today_items_sold": 0}

    today_revenue = float(today_df["Total_Amount"].sum())
    today_orders = int(today_df["Order_ID"].nunique())
    today_items_sold = int(today_df["Quantity"].sum())

    return {
        "today_revenue": today_revenue,
        "today_orders": today_orders,
        "today_items_sold": today_items_sold
    }


def get_category_analysis(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculates category-wise revenue, total quantity sold, order count, and revenue share %.
    """
    if df is None or df.empty:
        return pd.DataFrame(columns=["Category", "Total Revenue", "Items Sold", "Order Count", "Revenue Share %"])

    cat_df = df.groupby("Category").agg(
        Total_Revenue=("Total_Amount", "sum"),
        Items_Sold=("Quantity", "sum"),
        Order_Count=("Order_ID", "nunique")
    ).reset_index()

    total_rev = cat_df["Total_Revenue"].sum()
    cat_df["Revenue_Share_%"] = (cat_df["Total_Revenue"] / total_rev * 100).round(2) if total_rev > 0 else 0.0

    # Sort descending by total revenue
    cat_df = cat_df.sort_values(by="Total_Revenue", ascending=False).reset_index(drop=True)
    cat_df.columns = ["Category", "Total Revenue", "Items Sold", "Order Count", "Revenue Share %"]
    return cat_df


def get_top_selling_items(df: pd.DataFrame, top_n: int = 10) -> pd.DataFrame:
    """
    Returns top N selling items by quantity sold.
    """
    if df is None or df.empty:
        return pd.DataFrame(columns=["Food Item", "Category", "Quantity Sold", "Total Revenue"])

    item_df = df.groupby(["Food_Item", "Category"]).agg(
        Quantity_Sold=("Quantity", "sum"),
        Total_Revenue=("Total_Amount", "sum")
    ).reset_index()

    item_df = item_df.sort_values(by="Quantity_Sold", ascending=False).head(top_n).reset_index(drop=True)
    item_df.columns = ["Food Item", "Category", "Quantity Sold", "Total Revenue"]
    return item_df


def get_daily_revenue(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculates daily revenue trend dataframe sorted chronologically.
    """
    if df is None or df.empty:
        return pd.DataFrame(columns=["Date", "Total Revenue", "Total Orders"])

    df_copy = df.copy()
    df_copy["Date"] = pd.to_datetime(df_copy["Date"]).dt.date

    daily_df = df_copy.groupby("Date").agg(
        Total_Revenue=("Total_Amount", "sum"),
        Total_Orders=("Order_ID", "nunique")
    ).reset_index()

    daily_df = daily_df.sort_values(by="Date").reset_index(drop=True)
    daily_df.columns = ["Date", "Total Revenue", "Total Orders"]
    return daily_df


def get_monthly_revenue(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculates monthly revenue breakdown dataframe.
    """
    if df is None or df.empty:
        return pd.DataFrame(columns=["Month", "Total Revenue", "Total Orders", "Avg Order Value"])

    df_copy = df.copy()
    df_copy["Year_Month"] = pd.to_datetime(df_copy["Date"]).dt.to_period("M").astype(str)

    monthly_df = df_copy.groupby("Year_Month").agg(
        Total_Revenue=("Total_Amount", "sum"),
        Total_Orders=("Order_ID", "nunique")
    ).reset_index()

    monthly_df["Avg_Order_Value"] = (monthly_df["Total_Revenue"] / monthly_df["Total_Orders"]).round(2)
    monthly_df = monthly_df.sort_values(by="Year_Month").reset_index(drop=True)
    monthly_df.columns = ["Month", "Total Revenue", "Total Orders", "Avg Order Value"]
    return monthly_df


def get_order_type_analysis(df: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregates revenue and count by Order Type (Dine In, Take Away, Delivery).
    """
    if df is None or df.empty:
        return pd.DataFrame(columns=["Order Type", "Total Revenue", "Order Count"])

    ot_df = df.groupby("Order_Type").agg(
        Total_Revenue=("Total_Amount", "sum"),
        Order_Count=("Order_ID", "nunique")
    ).reset_index()

    ot_df = ot_df.sort_values(by="Total_Revenue", ascending=False).reset_index(drop=True)
    ot_df.columns = ["Order Type", "Total Revenue", "Order Count"]
    return ot_df


def get_payment_mode_analysis(df: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregates revenue and count by Payment Mode (Cash, UPI, Card).
    """
    if df is None or df.empty:
        return pd.DataFrame(columns=["Payment Mode", "Total Revenue", "Order Count"])

    pm_df = df.groupby("Payment_Mode").agg(
        Total_Revenue=("Total_Amount", "sum"),
        Order_Count=("Order_ID", "nunique")
    ).reset_index()

    pm_df = pm_df.sort_values(by="Total_Revenue", ascending=False).reset_index(drop=True)
    pm_df.columns = ["Payment Mode", "Total Revenue", "Order Count"]
    return pm_df


def generate_daily_report(df: pd.DataFrame) -> pd.DataFrame:
    """
    Generates comprehensive daily report table with summary statistics per day.
    """
    daily_rev = get_daily_revenue(df)
    if daily_rev.empty:
        return daily_rev

    daily_rev["Avg Order Value"] = (daily_rev["Total Revenue"] / daily_rev["Total Orders"]).round(2)
    return daily_rev


def generate_monthly_report(df: pd.DataFrame) -> pd.DataFrame:
    """
    Generates monthly revenue report table.
    """
    return get_monthly_revenue(df)


if __name__ == "__main__":
    import sys
    # Ensure stdout handles unicode characters like ₹ on Windows console
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    from database import load_orders
    print("=" * 60)
    print("  RESTAURANT ORDER ANALYSIS - DIRECT SUMMARY REPORT")
    print("=" * 60)
    
    orders = load_orders()
    if orders.empty:
        print("No orders found in database.")
    else:
        kpis = calculate_kpis(orders)
        print(f"Total Orders:          {kpis['total_orders']}")
        print(f"Total Items Sold:      {kpis['total_items_sold']}")
        print(f"Total Revenue:         ₹{kpis['total_revenue']:,.2f}")
        print(f"Average Order Value:   ₹{kpis['avg_order_value']:,.2f}")
        print(f"Highest Selling Item:  {kpis['highest_selling_item']}")
        print(f"Highest Revenue Item:  {kpis['highest_revenue_item']}")
        print("-" * 60)
        print("\nCATEGORY ANALYSIS:")
        print(get_category_analysis(orders).to_string(index=False))
        print("\nMONTHLY REVENUE:")
        print(get_monthly_revenue(orders).to_string(index=False))
        print("=" * 60)

