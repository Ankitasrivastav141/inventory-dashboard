"""
generate_data.py
Generates a realistic synthetic inventory dataset for the Inventory Management Dashboard.
Run this once to create data/inventory.csv before launching app.py.
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta

np.random.seed(42)

# ---------------------------------------------------------
# Reference data
# ---------------------------------------------------------
categories = {
    "Electronics": ["Wireless Mouse", "USB-C Hub", "Bluetooth Speaker", "Webcam HD",
                    "Mechanical Keyboard", "Power Bank", "HDMI Cable", "Laptop Stand"],
    "Office Supplies": ["A4 Paper Ream", "Stapler", "Sticky Notes", "Ballpoint Pens (Box)",
                        "File Folders", "Whiteboard Markers", "Desk Organizer", "Notebook"],
    "Furniture": ["Office Chair", "Standing Desk", "Bookshelf", "Filing Cabinet",
                  "Monitor Arm", "Conference Table", "Cubicle Partition", "Desk Lamp"],
    "Groceries": ["Basmati Rice 5kg", "Olive Oil 1L", "Green Tea Box", "Almonds 500g",
                  "Whole Wheat Flour", "Honey Jar", "Peanut Butter", "Instant Coffee"],
    "Apparel": ["Cotton T-Shirt", "Denim Jeans", "Running Shoes", "Winter Jacket",
                "Formal Shirt", "Wool Socks (Pack)", "Baseball Cap", "Rain Poncho"],
    "Health & Beauty": ["Hand Sanitizer 500ml", "Face Moisturizer", "Vitamin C Tablets",
                        "Shampoo 400ml", "Sunscreen SPF50", "Electric Toothbrush",
                        "First Aid Kit", "Multivitamin Bottle"],
}

suppliers = [
    "Nova Supply Co.", "BrightPath Distributors", "Meridian Wholesale",
    "Summit Traders", "Vertex Logistics", "Alpine Goods Ltd.",
    "Harborline Imports", "Crestview Suppliers",
]

warehouses = ["Warehouse A - North", "Warehouse B - South", "Warehouse C - East", "Warehouse D - West"]

# Per-category typical unit cost ranges (min, max) in currency units
category_cost_range = {
    "Electronics": (8, 120),
    "Office Supplies": (1, 25),
    "Furniture": (40, 350),
    "Groceries": (2, 30),
    "Apparel": (5, 60),
    "Health & Beauty": (3, 35),
}

# Markup range applied to unit cost to get selling price
markup_range = (1.25, 1.9)

rows = []
sku_counter = 1000

for category, products in categories.items():
    for product in products:
        # Each product may exist across 1-3 warehouses as separate stock records
        n_records = np.random.choice([1, 2, 3], p=[0.5, 0.35, 0.15])
        chosen_warehouses = np.random.choice(warehouses, size=n_records, replace=False)

        base_cost = np.random.uniform(*category_cost_range[category])
        unit_cost = round(base_cost, 2)
        unit_price = round(unit_cost * np.random.uniform(*markup_range), 2)

        supplier = np.random.choice(suppliers)
        reorder_point = int(np.random.randint(15, 60))
        lead_time_days = int(np.random.randint(3, 21))

        for wh in chosen_warehouses:
            sku_counter += 1
            sku = f"SKU-{sku_counter}"

            # Stock quantity - engineered so a meaningful chunk fall below reorder point
            roll = np.random.rand()
            if roll < 0.15:
                quantity = int(np.random.randint(0, max(1, reorder_point // 3)))  # critical
            elif roll < 0.30:
                quantity = int(np.random.randint(reorder_point // 3, reorder_point))  # low
            else:
                quantity = int(np.random.randint(reorder_point, reorder_point * 6))  # healthy

            last_restock_days_ago = int(np.random.randint(1, 120))
            last_restock_date = datetime.now() - timedelta(days=last_restock_days_ago)

            monthly_units_sold = int(np.random.randint(5, 200))

            rows.append({
                "SKU": sku,
                "Product": product,
                "Category": category,
                "Supplier": supplier,
                "Warehouse": wh,
                "Quantity_In_Stock": quantity,
                "Reorder_Point": reorder_point,
                "Unit_Cost": unit_cost,
                "Unit_Price": unit_price,
                "Lead_Time_Days": lead_time_days,
                "Last_Restock_Date": last_restock_date.strftime("%Y-%m-%d"),
                "Monthly_Units_Sold": monthly_units_sold,
            })

df = pd.DataFrame(rows)

# Derived columns
df["Inventory_Value"] = (df["Quantity_In_Stock"] * df["Unit_Cost"]).round(2)
df["Potential_Revenue"] = (df["Quantity_In_Stock"] * df["Unit_Price"]).round(2)


def stock_status(row):
    if row["Quantity_In_Stock"] == 0:
        return "Out of Stock"
    elif row["Quantity_In_Stock"] < row["Reorder_Point"] * 0.5:
        return "Critical"
    elif row["Quantity_In_Stock"] < row["Reorder_Point"]:
        return "Low"
    else:
        return "Healthy"


df["Stock_Status"] = df.apply(stock_status, axis=1)

import os
os.makedirs("data", exist_ok=True)
df.to_csv("data/inventory.csv", index=False)

print(f"Generated {len(df)} inventory records across {df['Category'].nunique()} categories "
      f"and {df['Supplier'].nunique()} suppliers.")
print(f"Saved to data/inventory.csv")
print(df["Stock_Status"].value_counts())
