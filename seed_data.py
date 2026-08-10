# =============================================================================
# seed_data.py  ·  Populate sample restaurant orders if database is empty
# =============================================================================

import database
from datetime import date, timedelta
import random

def seed_sample_orders():
    df = database.load_orders()
    if not df.empty and len(df) >= 10:
        print(f"Database already contains {len(df)} orders. Skipping seed.")
        return

    print("Seeding sample restaurant orders...")
    
    customers = ["Rahul Sharma", "Priya Patel", "Amit Verma", "Neha Singh", "Vikram Malhotra", "Ananya Roy", "Rohan Mehta", "Sneha Gupta", "Karan Kapoor", "Divya Joshi"]
    
    menu_items = [
        ("Paneer Butter Masala", "Main Course", 280.0),
        ("Dal Makhani", "Main Course", 220.0),
        ("Garlic Naan", "Breads", 60.0),
        ("Butter Tandoori Roti", "Breads", 35.0),
        ("Chicken Biryani", "Rice & Biryani", 320.0),
        ("Veg Dum Biryani", "Rice & Biryani", 250.0),
        ("Chicken Tikka", "Starters", 290.0),
        ("Veg Spring Rolls", "Starters", 180.0),
        ("Gulab Jamun (2 pcs)", "Desserts", 90.0),
        ("Sizzling Brownie with Ice Cream", "Desserts", 180.0),
        ("Cold Coffee", "Beverages", 120.0),
        ("Fresh Lime Soda", "Beverages", 80.0),
        ("Tomato Soup", "Soups", 110.0),
        ("Manchow Soup", "Soups", 130.0),
        ("Caesar Salad", "Salads", 160.0),
        ("Cheese Garlic Bread", "Fast Food", 140.0),
        ("Chef's Special Thali", "Specials", 350.0)
    ]

    order_types = ["Dine In", "Take Away", "Delivery"]
    payment_modes = ["Cash", "UPI", "Card"]

    today = date.today()

    # Generate sample orders spread over the last 30 days
    for i in range(35):
        days_ago = random.randint(0, 30)
        order_date = today - timedelta(days=days_ago)
        
        customer = random.choice(customers)
        item, category, unit_price = random.choice(menu_items)
        quantity = random.randint(1, 4)
        order_type = random.choice(order_types)
        payment_mode = random.choice(payment_modes)

        database.add_order(
            customer_name=customer,
            order_date=order_date,
            food_item=item,
            category=category,
            quantity=quantity,
            unit_price=unit_price,
            order_type=order_type,
            payment_mode=payment_mode
        )

    print("Successfully seeded sample restaurant orders into database!")

if __name__ == "__main__":
    seed_sample_orders()
