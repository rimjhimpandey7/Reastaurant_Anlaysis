# =============================================================================
# app.py  ·  Restaurant Order Record and Analysis System
# Main Streamlit Web Application Entry Point
# =============================================================================

import streamlit as st
import pandas as pd
from datetime import date, datetime
import os

# Import custom modules
from database import (
    initialize_database,
    load_orders,
    add_order,
    update_order,
    delete_order,
    generate_order_id,
    search_orders,
    filter_orders,
    get_menu_catalog,
    CATEGORIES,
    ORDER_TYPES,
    PAYMENT_MODES
)
from analysis import (
    calculate_kpis,
    get_today_metrics,
    get_category_analysis,
    get_top_selling_items,
    get_daily_revenue,
    get_monthly_revenue,
    generate_daily_report,
    generate_monthly_report,
    get_order_type_analysis,
    get_payment_mode_analysis
)
from utils import (
    apply_custom_css,
    render_metric_card,
    validate_order_input,
    create_revenue_trend_chart,
    create_category_pie_chart,
    create_top_items_bar_chart,
    create_monthly_revenue_chart,
    create_payment_order_type_charts,
    export_to_csv,
    export_to_excel
)

# ─────────────────────────────────────────────────────────────────────────────
# PAGE CONFIGURATION (Must be first Streamlit command)
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Restaurant Order System",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply custom glassmorphic CSS theme
apply_custom_css()

# Auto-initialize database file on app launch
initialize_database()

# ─────────────────────────────────────────────────────────────────────────────
# SIDEBAR NAVIGATION
# ─────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/3448/3448609.png", width=70)
    st.markdown("## **GrandTable OS**")
    st.caption("Restaurant Order Record & Analytics")
    st.markdown("---")

    menu_option = st.radio(
        "**MAIN NAVIGATION**",
        options=[
            " Dashboard",
            " Add Order",
            " View Orders",
            " Search & Manage",
            " Analytics",
            " Reports & Downloads"
        ],
        index=0
    )

    st.markdown("---")
    if st.button("🔄 Refresh Data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    st.markdown("<br><br>", unsafe_allow_html=True)
    st.caption("v1.0.0 • Python + Streamlit + Excel DB")

# Clean menu selection string (remove icons)
page = menu_option.strip()


# =============================================================================
# 1. DASHBOARD PAGE
# =============================================================================
if page == "Dashboard":
    # Header Banner
    st.markdown("""
        <div class="dashboard-header">
            <div class="dashboard-title">🍽️ Restaurant Sales Dashboard</div>
            <div class="dashboard-subtitle">Real-time order metrics, total revenue snapshot, and visual sales performance.</div>
        </div>
    """, unsafe_allow_html=True)

    df_orders = load_orders()
    kpis = calculate_kpis(df_orders)
    today_stats = get_today_metrics(df_orders)

    # ── KEY PERFORMANCE INDICATORS (KPI TILE GRID) ─────────────────────────
    st.markdown("### 📈 Key Performance Indicators")
    c1, c2, c3, c4 = st.columns(4)

    with c1:
        render_metric_card("Total Revenue", f"₹{kpis['total_revenue']:,.2f}", f"Across {kpis['total_orders']} orders", "#FF6B6B")
    with c2:
        render_metric_card("Total Orders", f"{kpis['total_orders']:,}", f"{kpis['total_items_sold']:,} items sold", "#3B82F6")
    with c3:
        render_metric_card("Avg Order Value", f"₹{kpis['avg_order_value']:,.2f}", "Revenue per order", "#10B981")
    with c4:
        render_metric_card("Today's Revenue", f"₹{today_stats['today_revenue']:,.2f}", f"{today_stats['today_orders']} orders today", "#F59E0B")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── HIGHLIGHTS SNAPSHOT ROW ──────────────────────────────────────────────
    c_h1, c_h2, c_h3 = st.columns(3)
    with c_h1:
        st.info(f"⭐ **Highest Selling Item:**\n\n{kpis['highest_selling_item']}")
    with c_h2:
        st.success(f"💰 **Top Revenue Food:**\n\n{kpis['highest_revenue_item']}")
    with c_h3:
        st.warning(f"📉 **Lowest Selling Item:**\n\n{kpis['lowest_selling_item']}")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── INTERACTIVE CHARTS SECTION ───────────────────────────────────────────
    st.markdown("### 📊 Interactive Visual Insights")
    chart_col1, chart_col2 = st.columns(2)

    daily_rev_df = get_daily_revenue(df_orders)
    cat_rev_df = get_category_analysis(df_orders)

    with chart_col1:
        st.plotly_chart(create_revenue_trend_chart(daily_rev_df), use_container_width=True)

    with chart_col2:
        st.plotly_chart(create_category_pie_chart(cat_rev_df), use_container_width=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Top items horizontal bar chart
    top_items_df = get_top_selling_items(df_orders, top_n=10)
    st.plotly_chart(create_top_items_bar_chart(top_items_df), use_container_width=True)


# =============================================================================
# 2. ADD ORDER PAGE
# =============================================================================
elif page == "Add Order":
    st.markdown("""
        <div class="dashboard-header">
            <div class="dashboard-title">➕ Add New Customer Order</div>
            <div class="dashboard-subtitle">Select category to filter food items, auto-generate price, and record orders.</div>
        </div>
    """, unsafe_allow_html=True)

    # Auto-generate next Order ID and get menu catalog
    next_order_id = generate_order_id()
    menu_catalog = get_menu_catalog()

    # Initialize session state keys if not present
    if "add_category" not in st.session_state:
        st.session_state["add_category"] = "Select Category"
    if "add_item_selection" not in st.session_state:
        st.session_state["add_item_selection"] = "-- Select Food Item --"
    if "add_unit_price" not in st.session_state:
        st.session_state["add_unit_price"] = 0.0

    # Callback when category is changed: reset item selection if it doesn't match new category
    def on_category_select():
        selected_cat = st.session_state.get("add_category")
        selected_item = st.session_state.get("add_item_selection")
        if selected_item in menu_catalog and selected_cat not in ["Select Category", "All"]:
            if menu_catalog[selected_item]["category"] != selected_cat:
                st.session_state["add_item_selection"] = "-- Select Food Item --"
                st.session_state["add_unit_price"] = 0.0

    # Callback when food item is selected: auto-fill unit price and sync category
    def on_food_item_select():
        selected = st.session_state.get("add_item_selection")
        if selected in menu_catalog:
            st.session_state["add_unit_price"] = float(menu_catalog[selected]["price"])
            st.session_state["add_category"] = menu_catalog[selected]["category"]
        elif selected == "➕ Custom / New Item...":
            st.session_state["add_unit_price"] = 0.0

    # Determine filtered food items list based on selected category
    current_cat = st.session_state.get("add_category", "Select Category")
    if current_cat and current_cat not in ["Select Category", "All"]:
        filtered_items = [item for item, meta in menu_catalog.items() if meta["category"] == current_cat]
    else:
        filtered_items = list(menu_catalog.keys())

    item_options = ["-- Select Food Item --"] + sorted(filtered_items) + ["➕ Custom / New Item..."]

    # Ensure selected item exists in options
    if st.session_state.get("add_item_selection") not in item_options:
        st.session_state["add_item_selection"] = "-- Select Food Item --"
        st.session_state["add_unit_price"] = 0.0

    st.markdown(f"#### 📝 **Order Reference ID:** `{next_order_id}`")
    st.caption("⚡ **Category-Filtered Menu:** Select a category to view matching items. Selecting an item auto-generates its price.")

    col1, col2 = st.columns(2)

    with col1:
        customer_name = st.text_input("Customer Name *", placeholder="e.g. Rahul Sharma", key="add_customer_name")
        order_date = st.date_input("Order Date *", value=date.today())

        category = st.selectbox(
            "1. Select Category *",
            options=["Select Category"] + CATEGORIES,
            key="add_category",
            on_change=on_category_select
        )
        quantity = st.number_input("Quantity *", min_value=1, value=1, step=1)

    with col2:
        selected_item = st.selectbox(
            "2. Select Food Item Name *",
            options=item_options,
            key="add_item_selection",
            on_change=on_food_item_select
        )

        if selected_item == "➕ Custom / New Item...":
            food_item = st.text_input("Custom Food Item Name *", placeholder="e.g. Chole Bhature", key="custom_food_name")
        elif selected_item != "-- Select Food Item --":
            food_item = selected_item
        else:
            food_item = ""

        # Price input field - pre-filled automatically
        unit_price = st.number_input(
            "3. Price Per Item (₹) *",
            min_value=0.0,
            step=10.0,
            key="add_unit_price"
        )

        order_type = st.selectbox("Order Type *", options=ORDER_TYPES)
        payment_mode = st.selectbox("Payment Mode *", options=PAYMENT_MODES)

    # Real-time calculated total preview
    calculated_total = round(quantity * unit_price, 2)

    if selected_item in menu_catalog:
        st.info(f"💡 **Selected:** *{selected_item}* | Category: **{menu_catalog[selected_item]['category']}** | Auto-Price: **₹{menu_catalog[selected_item]['price']:,.2f}**")

    st.markdown(f"### 💳 **Calculated Total Amount:** `₹{calculated_total:,.2f}`")

    submitted = st.button("🚀 Submit & Save Order", use_container_width=True, type="primary")

    if submitted:
        # Validate user inputs
        is_valid, error_msg = validate_order_input(
            customer_name=customer_name,
            food_item=food_item,
            category=category,
            quantity=quantity,
            unit_price=unit_price
        )

        if not is_valid:
            st.error(f"❌ **Validation Error:** {error_msg}")
        else:
            success, new_id, err = add_order(
                customer_name=customer_name,
                order_date=order_date,
                food_item=food_item,
                category=category,
                quantity=quantity,
                unit_price=unit_price,
                order_type=order_type,
                payment_mode=payment_mode
            )

            if success:
                st.balloons()
                st.success(f"✅ **Order Successfully Saved!** Generated Order ID: `{new_id}` (Total: ₹{calculated_total:,.2f})")
                # Reset state keys for next entry
                st.session_state["add_item_selection"] = "-- Select Food Item --"
                st.session_state["add_unit_price"] = 0.0
                st.session_state["add_category"] = "Select Category"
                if "add_customer_name" in st.session_state:
                    st.session_state["add_customer_name"] = ""
                st.rerun()
            else:
                st.error(f"❌ **Database Error:** {err}")


# =============================================================================
# 3. VIEW ORDERS PAGE
# =============================================================================
elif page == "View Orders":
    st.markdown("""
        <div class="dashboard-header">
            <div class="dashboard-title">📋 View All Order Records</div>
            <div class="dashboard-subtitle">Browse, filter, and inspect recorded restaurant orders.</div>
        </div>
    """, unsafe_allow_html=True)

    df_orders = load_orders()

    if df_orders.empty:
        st.warning("⚠️ No orders found in the database. Add your first order using the 'Add Order' tab.")
    else:
        st.markdown("### 🔍 **Filters & Search**")
        f1, f2, f3, f4 = st.columns(4)

        with f1:
            cat_filter = st.selectbox("Filter Category", options=["All"] + CATEGORIES)
        with f2:
            ot_filter = st.selectbox("Filter Order Type", options=["All"] + ORDER_TYPES)
        with f3:
            pm_filter = st.selectbox("Filter Payment Mode", options=["All"] + PAYMENT_MODES)
        with f4:
            cust_search = st.text_input("Customer / Food Search", placeholder="Type name...")

        # Apply filters
        df_filtered = filter_orders(
            df=df_orders,
            category=cat_filter,
            customer_name=cust_search,
            order_type=ot_filter,
            payment_mode=pm_filter
        )

        st.markdown(f"**Showing {len(df_filtered)} of {len(df_orders)} total orders**")

        # Formatted Display Table
        st.dataframe(
            df_filtered.style.format({
                "Unit_Price": "₹{:,.2f}",
                "Total_Amount": "₹{:,.2f}",
                "Quantity": "{:,}"
            }),
            use_container_width=True,
            height=450
        )


# =============================================================================
# 4. SEARCH & MANAGE (UPDATE / DELETE) PAGE
# =============================================================================
elif page == "Search & Manage":
    st.markdown("""
        <div class="dashboard-header">
            <div class="dashboard-title">🔍 Search, Update & Delete Orders</div>
            <div class="dashboard-subtitle">Locate specific records by ID or Customer Name to modify or remove.</div>
        </div>
    """, unsafe_allow_html=True)

    df_orders = load_orders()

    if df_orders.empty:
        st.warning("⚠️ Database is empty.")
    else:
        search_query = st.text_input("🔎 Search by Order ID, Customer Name, or Food Item:", placeholder="e.g. ORD-1001 or Rahul")

        df_results = search_orders(search_query) if search_query else df_orders

        st.dataframe(df_results, use_container_width=True, height=250)

        st.markdown("---")
        action_type = st.radio("Select Action:", options=["✏️ Update Order", "🗑️ Delete Order"], horizontal=True)

        if action_type == "✏️ Update Order":
            st.markdown("### ✏️ **Update Order Record**")
            order_ids = df_orders["Order_ID"].tolist()
            selected_id = st.selectbox("Select Order ID to Update:", options=order_ids)

            if selected_id:
                matching_rows = df_orders[df_orders["Order_ID"] == str(selected_id)]
                if not matching_rows.empty:
                    row = matching_rows.iloc[0]

                    with st.form("update_order_form"):
                        col1, col2 = st.columns(2)

                        with col1:
                            u_cust = st.text_input("Customer Name", value=row["Customer_Name"])
                            u_date = st.date_input("Date", value=row["Date"] if pd.notnull(row["Date"]) else date.today())
                            u_cat = st.selectbox("Category", options=CATEGORIES, index=CATEGORIES.index(row["Category"]) if row["Category"] in CATEGORIES else 0)
                            u_qty = st.number_input("Quantity", min_value=1, value=int(row["Quantity"]))

                        with col2:
                            u_food = st.text_input("Food Item", value=row["Food_Item"])
                            u_price = st.number_input("Unit Price (₹)", min_value=0.0, value=float(row["Unit_Price"]))
                            u_type = st.selectbox("Order Type", options=ORDER_TYPES, index=ORDER_TYPES.index(row["Order_Type"]) if row["Order_Type"] in ORDER_TYPES else 0)
                            u_pay = st.selectbox("Payment Mode", options=PAYMENT_MODES, index=PAYMENT_MODES.index(row["Payment_Mode"]) if row["Payment_Mode"] in PAYMENT_MODES else 0)

                        u_total = round(u_qty * u_price, 2)
                        st.markdown(f"**Updated Total:** `₹{u_total:,.2f}`")

                        update_btn = st.form_submit_button("💾 Save Changes", use_container_width=True)

                        if update_btn:
                            is_valid, err_msg = validate_order_input(u_cust, u_food, u_cat, u_qty, u_price)
                            if not is_valid:
                                st.error(f"❌ {err_msg}")
                            else:
                                ok, msg = update_order(selected_id, u_cust, u_date, u_food, u_cat, u_qty, u_price, u_type, u_pay)
                                if ok:
                                    st.success(f"✅ {msg}")
                                    st.rerun()
                                else:
                                    st.error(f"❌ {msg}")

        elif action_type == "🗑️ Delete Order":
            st.markdown("### 🗑️ **Delete Order Record**")
            order_ids = df_orders["Order_ID"].tolist()
            del_id = st.selectbox("Select Order ID to Delete:", options=order_ids)

            if del_id:
                matching_del = df_orders[df_orders["Order_ID"] == str(del_id)]
                if not matching_del.empty:
                    target_row = matching_del.iloc[0]
                    st.warning(f"⚠️ Are you sure you want to delete order **{del_id}** for customer **{target_row['Customer_Name']}** (Amount: ₹{target_row['Total_Amount']:,.2f})?")

                    if st.button("🔴 Confirm Permanent Deletion", use_container_width=True):
                        ok, msg = delete_order(del_id)
                        if ok:
                            st.success(f"✅ {msg}")
                            st.rerun()
                        else:
                            st.error(f"❌ {msg}")


# =============================================================================
# 5. ANALYTICS PAGE
# =============================================================================
elif page == "Analytics":
    st.markdown("""
        <div class="dashboard-header">
            <div class="dashboard-title">📊 Deep-Dive Analytics & Insights</div>
            <div class="dashboard-subtitle">In-depth breakdown of category share, monthly performance, and payment distributions.</div>
        </div>
    """, unsafe_allow_html=True)

    df_orders = load_orders()

    if df_orders.empty:
        st.warning("⚠️ No data available for analytics.")
    else:
        # Category Breakdown Table & Donut
        st.markdown("### 📂 **Category Sales Analysis**")
        cat_df = get_category_analysis(df_orders)

        c1, c2 = st.columns([0.4, 0.6])
        with c1:
            st.dataframe(
                cat_df.style.format({"Total Revenue": "₹{:,.2f}", "Revenue Share %": "{:.2f}%"}),
                use_container_width=True,
                height=350
            )
        with c2:
            st.plotly_chart(create_category_pie_chart(cat_df), use_container_width=True)

        st.markdown("---")

        # Monthly Revenue Bar Chart
        st.markdown("### 📅 **Monthly Performance Trend**")
        monthly_df = get_monthly_revenue(df_orders)
        st.plotly_chart(create_monthly_revenue_chart(monthly_df), use_container_width=True)

        st.markdown("---")

        # Distribution Charts
        st.markdown("### 💳 **Order Types & Payment Modes**")
        fig_ot, fig_pm = create_payment_order_type_charts(df_orders)
        col_a, col_b = st.columns(2)
        with col_a:
            st.plotly_chart(fig_ot, use_container_width=True)
        with col_b:
            st.plotly_chart(fig_pm, use_container_width=True)


# =============================================================================
# 6. REPORTS & DOWNLOADS PAGE
# =============================================================================
elif page == "Reports & Downloads":
    st.markdown("""
        <div class="dashboard-header">
            <div class="dashboard-title">📑 Reports & Data Exports</div>
            <div class="dashboard-subtitle">Generate daily and monthly reports, export data to Excel or CSV files.</div>
        </div>
    """, unsafe_allow_html=True)

    df_orders = load_orders()

    if df_orders.empty:
        st.warning("⚠️ No records available to generate reports.")
    else:
        tab1, tab2, tab3 = st.tabs(["📆 Daily Report", "🗓️ Monthly Report", "⬇️ Download Excel / CSV"])

        with tab1:
            st.markdown("### 📆 **Daily Summary Report**")
            daily_rep = generate_daily_report(df_orders)
            st.dataframe(
                daily_rep.style.format({"Total Revenue": "₹{:,.2f}", "Avg Order Value": "₹{:,.2f}"}),
                use_container_width=True
            )

        with tab2:
            st.markdown("### 🗓️ **Monthly Summary Report**")
            monthly_rep = generate_monthly_report(df_orders)
            st.dataframe(
                monthly_rep.style.format({"Total Revenue": "₹{:,.2f}", "Avg Order Value": "₹{:,.2f}"}),
                use_container_width=True
            )

        with tab3:
            st.markdown("### ⬇️ **Export Full Data Reports**")
            st.write("Download complete restaurant order records in your preferred format.")

            col_down1, col_down2 = st.columns(2)

            # Excel Download
            excel_bytes = export_to_excel(df_orders, sheet_name="Orders Report")
            with col_down1:
                st.download_button(
                    label="🟢 Download Complete Excel Report (.xlsx)",
                    data=excel_bytes,
                    file_name=f"Restaurant_Orders_Report_{date.today()}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True
                )

            # CSV Download
            csv_bytes = export_to_csv(df_orders)
            with col_down2:
                st.download_button(
                    label="📄 Download CSV Export (.csv)",
                    data=csv_bytes,
                    file_name=f"Restaurant_Orders_{date.today()}.csv",
                    mime="text/csv",
                    use_container_width=True
                )


if __name__ == "__main__":
    import subprocess
    import sys

    # If user executes 'python app.py' directly, launch Streamlit automatically
    try:
        from streamlit.runtime.scriptrunner import get_script_run_ctx
        if get_script_run_ctx() is None:
            print("Launching Streamlit Web Application...")
            subprocess.run([sys.executable, "-m", "streamlit", "run", __file__])
    except Exception:
        subprocess.run([sys.executable, "-m", "streamlit", "run", __file__])

