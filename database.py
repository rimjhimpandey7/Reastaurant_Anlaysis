# =============================================================================
# database.py  ·  Restaurant Order Record and Analysis System
# Data Access Layer (DAL) using Excel (.xlsx) as persistent database
# =============================================================================

import os
import pandas as pd
from datetime import datetime, date
from typing import Optional, List, Tuple, Dict, Any

# ─────────────────────────────────────────────────────────────────────────────
# CONSTANTS & CONFIGURATION
# ─────────────────────────────────────────────────────────────────────────────

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
EXCEL_FILE = "restaurant_orders.xlsx"
EXCEL_PATH = os.path.join(DATA_DIR, EXCEL_FILE)
SHEET_NAME = "Orders"

# Excel Database Columns as required by specification
COLUMNS = [
    "Order_ID",
    "Customer_Name",
    "Date",
    "Food_Item",
    "Category",
    "Quantity",
    "Unit_Price",
    "Total_Amount",
    "Order_Type",
    "Payment_Mode"
]

CATEGORIES = [
    "Starters",
    "Main Course",
    "Breads",
    "Rice & Biryani",
    "Desserts",
    "Beverages",
    "Soups",
    "Salads",
    "Fast Food",
    "Specials"
]

ORDER_TYPES = ["Dine In", "Take Away", "Delivery"]
PAYMENT_MODES = ["Cash", "UPI", "Card"]

DEFAULT_MENU_ITEMS = [
    {"food_item": "Paneer Butter Masala", "category": "Main Course", "price": 280.0},
    {"food_item": "Dal Makhani", "category": "Main Course", "price": 220.0},
    {"food_item": "Kadai Paneer", "category": "Main Course", "price": 260.0},
    {"food_item": "Butter Chicken", "category": "Main Course", "price": 340.0},
    {"food_item": "Chicken Tikka Masala", "category": "Main Course", "price": 320.0},
    {"food_item": "Garlic Naan", "category": "Breads", "price": 60.0},
    {"food_item": "Butter Tandoori Roti", "category": "Breads", "price": 35.0},
    {"food_item": "Plain Naan", "category": "Breads", "price": 45.0},
    {"food_item": "Missi Roti", "category": "Breads", "price": 40.0},
    {"food_item": "Chicken Biryani", "category": "Rice & Biryani", "price": 320.0},
    {"food_item": "Veg Dum Biryani", "category": "Rice & Biryani", "price": 250.0},
    {"food_item": "Jeera Rice", "category": "Rice & Biryani", "price": 160.0},
    {"food_item": "Chicken Tikka", "category": "Starters", "price": 290.0},
    {"food_item": "Paneer Tikka", "category": "Starters", "price": 260.0},
    {"food_item": "Veg Spring Rolls", "category": "Starters", "price": 180.0},
    {"food_item": "Gulab Jamun (2 pcs)", "category": "Desserts", "price": 90.0},
    {"food_item": "Sizzling Brownie with Ice Cream", "category": "Desserts", "price": 180.0},
    {"food_item": "Rasgulla (2 pcs)", "category": "Desserts", "price": 80.0},
    {"food_item": "Cold Coffee", "category": "Beverages", "price": 120.0},
    {"food_item": "Fresh Lime Soda", "category": "Beverages", "price": 80.0},
    {"food_item": "Masala Chai", "category": "Beverages", "price": 40.0},
    {"food_item": "Tomato Soup", "category": "Soups", "price": 110.0},
    {"food_item": "Manchow Soup", "category": "Soups", "price": 130.0},
    {"food_item": "Caesar Salad", "category": "Salads", "price": 160.0},
    {"food_item": "Green Salad", "category": "Salads", "price": 90.0},
    {"food_item": "Cheese Garlic Bread", "category": "Fast Food", "price": 140.0},
    {"food_item": "Veg Burger", "category": "Fast Food", "price": 120.0},
    {"food_item": "Chef's Special Thali", "category": "Specials", "price": 350.0}
]


# ─────────────────────────────────────────────────────────────────────────────
# DATABASE INITIALIZATION & VERIFICATION
# ─────────────────────────────────────────────────────────────────────────────

def initialize_database() -> str:
    """
    Checks if the Excel database file exists in data/ directory.
    Creates the directory and Excel file with default header columns if missing.
    Returns the absolute path to the database file.
    """
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR, exist_ok=True)

    if not os.path.exists(EXCEL_PATH):
        df_empty = pd.DataFrame(columns=COLUMNS)
        with pd.ExcelWriter(EXCEL_PATH, engine="openpyxl") as writer:
            df_empty.to_excel(writer, sheet_name=SHEET_NAME, index=False)

    return os.path.abspath(EXCEL_PATH)


def load_orders() -> pd.DataFrame:
    """
    Loads all order records from the Excel file.
    Returns a Pandas DataFrame formatted with correct column data types.
    """
    initialize_database()

    try:
        df = pd.read_excel(EXCEL_PATH, sheet_name=SHEET_NAME)

        # Enforce column structure in case Excel file was modified externally
        for col in COLUMNS:
            if col not in df.columns:
                df[col] = None

        df = df[COLUMNS]

        # Ensure correct data types
        if not df.empty:
            df["Order_ID"] = df["Order_ID"].astype(str).str.replace(r"\.0$", "", regex=True)
            df["Customer_Name"] = df["Customer_Name"].astype(str)
            df["Food_Item"] = df["Food_Item"].astype(str)
            df["Category"] = df["Category"].astype(str)
            df["Order_Type"] = df["Order_Type"].astype(str)
            df["Payment_Mode"] = df["Payment_Mode"].astype(str)
            
            df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce").fillna(1).astype(int)
            df["Unit_Price"] = pd.to_numeric(df["Unit_Price"], errors="coerce").fillna(0.0).astype(float)
            df["Total_Amount"] = pd.to_numeric(df["Total_Amount"], errors="coerce").fillna(0.0).astype(float)
            
            # Format Date column
            df["Date"] = pd.to_datetime(df["Date"], errors="coerce").dt.date

        return df
    except Exception as e:
        # Fallback to empty DataFrame if file read encounters errors
        return pd.DataFrame(columns=COLUMNS)


def save_orders(df: pd.DataFrame) -> bool:
    """
    Writes the given DataFrame back to the Excel file.
    """
    initialize_database()
    try:
        # Re-ensure exact column order
        df = df[COLUMNS]
        with pd.ExcelWriter(EXCEL_PATH, engine="openpyxl") as writer:
            df.to_excel(writer, sheet_name=SHEET_NAME, index=False)
        return True
    except Exception as e:
        print(f"Error saving to database: {e}")
        return False


# ─────────────────────────────────────────────────────────────────────────────
# AUTO ORDER ID GENERATION
# ─────────────────────────────────────────────────────────────────────────────

def generate_order_id() -> str:
    """
    Automatically generates a sequential Order ID (e.g. ORD-1001, ORD-1002).
    """
    df = load_orders()
    if df.empty:
        return "ORD-1001"

    # Extract numeric part from Order_ID string (ORD-XXXX)
    numbers = []
    for oid in df["Order_ID"].dropna():
        oid_str = str(oid).strip().replace(".0", "")
        if oid_str.startswith("ORD-"):
            num_part = oid_str.replace("ORD-", "")
            if num_part.isdigit():
                numbers.append(int(num_part))
        elif oid_str.isdigit():
            numbers.append(int(oid_str))

    if numbers:
        next_num = max(numbers) + 1
    else:
        next_num = len(df) + 1001

    return f"ORD-{next_num}"


# ─────────────────────────────────────────────────────────────────────────────
# CRUD OPERATIONS (CREATE, READ, UPDATE, DELETE)
# ─────────────────────────────────────────────────────────────────────────────

def add_order(
    customer_name: str,
    order_date: date,
    food_item: str,
    category: str,
    quantity: int,
    unit_price: float,
    order_type: str,
    payment_mode: str
) -> Tuple[bool, str, Optional[str]]:
    """
    Adds a new order into the Excel database.
    Calculates Total_Amount = Quantity * Unit_Price automatically.
    Returns (success_status, order_id_or_message, error_message).
    """
    try:
        order_id = generate_order_id()
        total_amount = round(float(quantity * unit_price), 2)

        new_record = {
            "Order_ID": order_id,
            "Customer_Name": customer_name.strip(),
            "Date": order_date,
            "Food_Item": food_item.strip(),
            "Category": category,
            "Quantity": int(quantity),
            "Unit_Price": float(unit_price),
            "Total_Amount": float(total_amount),
            "Order_Type": order_type,
            "Payment_Mode": payment_mode
        }

        df = load_orders()
        new_df = pd.DataFrame([new_record])
        if df.empty:
            df = new_df[COLUMNS]
        else:
            df = pd.concat([df, new_df], ignore_index=True)

        if save_orders(df):
            return True, order_id, None
        else:
            return False, "", "Failed to save record to Excel file."
    except Exception as e:
        return False, "", str(e)


def update_order(
    order_id: str,
    customer_name: str,
    order_date: date,
    food_item: str,
    category: str,
    quantity: int,
    unit_price: float,
    order_type: str,
    payment_mode: str
) -> Tuple[bool, str]:
    """
    Updates an existing order matched by Order_ID.
    Returns (success_status, message).
    """
    df = load_orders()
    if df.empty:
        return False, "Database is empty."

    mask = df["Order_ID"] == str(order_id).strip()
    if not mask.any():
        return False, f"Order ID {order_id} not found."

    total_amount = round(float(quantity * unit_price), 2)

    df.loc[mask, "Customer_Name"] = customer_name.strip()
    df.loc[mask, "Date"] = order_date
    df.loc[mask, "Food_Item"] = food_item.strip()
    df.loc[mask, "Category"] = category
    df.loc[mask, "Quantity"] = int(quantity)
    df.loc[mask, "Unit_Price"] = float(unit_price)
    df.loc[mask, "Total_Amount"] = float(total_amount)
    df.loc[mask, "Order_Type"] = order_type
    df.loc[mask, "Payment_Mode"] = payment_mode

    if save_orders(df):
        return True, f"Order {order_id} updated successfully!"
    else:
        return False, "Failed to save updated order to Excel."


def delete_order(order_id: str) -> Tuple[bool, str]:
    """
    Deletes an order matched by Order_ID.
    Returns (success_status, message).
    """
    df = load_orders()
    if df.empty:
        return False, "Database is empty."

    initial_len = len(df)
    df_filtered = df[df["Order_ID"] != str(order_id).strip()]

    if len(df_filtered) == initial_len:
        return False, f"Order ID {order_id} not found."

    if save_orders(df_filtered):
        return True, f"Order {order_id} deleted successfully!"
    else:
        return False, "Failed to delete order from Excel."


# ─────────────────────────────────────────────────────────────────────────────
# QUERY & SEARCH HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def search_orders(query: str) -> pd.DataFrame:
    """
    Searches orders by Order ID or Customer Name.
    """
    df = load_orders()
    if df.empty or not query.strip():
        return df

    q = query.strip().lower()
    mask = (
        df["Order_ID"].astype(str).str.lower().str.contains(q, na=False) |
        df["Customer_Name"].astype(str).str.lower().str.contains(q, na=False) |
        df["Food_Item"].astype(str).str.lower().str.contains(q, na=False)
    )
    return df[mask]


def filter_orders(
    df: Optional[pd.DataFrame] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    category: str = "All",
    customer_name: str = "",
    order_type: str = "All",
    payment_mode: str = "All"
) -> pd.DataFrame:
    """
    Applies multi-criteria filtering on order records.
    """
    if df is None:
        df = load_orders()

    if df.empty:
        return df

    filtered_df = df.copy()

    # Date range filter
    if start_date:
        filtered_df = filtered_df[filtered_df["Date"] >= start_date]
    if end_date:
        filtered_df = filtered_df[filtered_df["Date"] <= end_date]

    # Category filter
    if category and category != "All":
        filtered_df = filtered_df[filtered_df["Category"] == category]

    # Customer Name search filter
    if customer_name.strip():
        c_name = customer_name.strip().lower()
        filtered_df = filtered_df[
            filtered_df["Customer_Name"].astype(str).str.lower().str.contains(c_name, na=False)
        ]

    # Order Type filter
    if order_type and order_type != "All":
        filtered_df = filtered_df[filtered_df["Order_Type"] == order_type]

    # Payment Mode filter
    if payment_mode and payment_mode != "All":
        filtered_df = filtered_df[filtered_df["Payment_Mode"] == payment_mode]

    return filtered_df


def get_menu_catalog() -> Dict[str, Dict[str, Any]]:
    """
    Returns a dictionary of food items mapped to their category and unit price.
    Combines pre-configured default menu items with any unique items previously saved in the Excel database.
    """
    catalog = {}
    for item in DEFAULT_MENU_ITEMS:
        catalog[item["food_item"]] = {
            "category": item["category"],
            "price": float(item["price"])
        }

    try:
        df = load_orders()
        if not df.empty:
            for _, row in df.iterrows():
                food = str(row.get("Food_Item", "")).strip()
                cat = str(row.get("Category", "")).strip()
                try:
                    price = float(row.get("Unit_Price", 0.0))
                except (ValueError, TypeError):
                    price = 0.0

                if food and food != "nan" and food != "None":
                    catalog[food] = {
                        "category": cat if cat in CATEGORIES else "Main Course",
                        "price": price if price > 0 else catalog.get(food, {}).get("price", 100.0)
                    }
    except Exception:
        pass

    return catalog

