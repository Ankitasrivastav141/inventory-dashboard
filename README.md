# 📦 Inventory Management Dashboard

An interactive inventory management dashboard built with **Streamlit** and **Plotly**, covering stock levels, low stock alerts, category analysis, supplier analysis, and inventory valuation.

## Features

- **📊 Stock Levels** — quantity on hand by product and warehouse, stock status breakdown
- **🚨 Low Stock Alerts** — flags Critical / Low / Out-of-Stock items against reorder points, with a reorder-urgency chart (lead time vs. shortfall) and a downloadable CSV report
- **🗂️ Category Analysis** — inventory value by category, a treemap drill-down to product level, and stock-vs-sales turnover signal
- **🚚 Supplier Analysis** — inventory value and reliability per supplier (average lead time vs. number of low-stock incidents)
- **💰 Inventory Valuation** — cost value vs. potential revenue, top products by value, valuation share by warehouse
- Sidebar filters for **category, supplier, warehouse, stock status**, plus a product/SKU search box
- CSV export buttons on the alerts and valuation tabs

## Project Structure

```
inventory-dashboard/
├── app.py                # Main Streamlit application
├── generate_data.py       # Generates synthetic sample data
├── data/
│   └── inventory.csv      # Generated sample dataset (created by generate_data.py)
├── requirements.txt
├── .gitignore
└── README.md
```

## Setup (Windows / PowerShell + VS Code)

1. **Open the project folder in VS Code**, then open a PowerShell terminal.

2. **Allow venv activation for this session** (only needed once per PowerShell session):
   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
   ```

3. **Create and activate a virtual environment**:
   ```powershell
   python -m venv venv
   venv\Scripts\Activate.ps1
   ```
   Confirm you see `(venv)` at the start of your prompt before continuing.

4. **Install dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```

5. **Generate the sample dataset**:
   ```powershell
   python generate_data.py
   ```
   This creates `data/inventory.csv` with ~80+ SKUs across 6 categories, 8 suppliers, and 4 warehouses.

6. **Run the app**:
   ```powershell
   streamlit run app.py
   ```
   The dashboard opens automatically at `http://localhost:8501`.

## Deploying to Streamlit Community Cloud

1. Push the project to GitHub:
   ```powershell
   git init
   git add .
   git commit -m "Initial commit: Inventory Management Dashboard"
   git branch -M main
   git remote add origin https://github.com/<your-username>/<your-repo>.git
   git push -u origin main
   ```
2. Go to [share.streamlit.io](https://share.streamlit.io), sign in with GitHub, and click **New app**.
3. Select your repository, branch (`main`), and set the main file path to `app.py`.
4. Click **Deploy**.

> **Note:** `data/inventory.csv` is committed to the repo so the deployed app has data to load immediately. If you'd rather regenerate it fresh on deploy, you can remove it from git and add a check in `app.py` that calls `generate_data.py` when the file is missing.

## Using Your Own Data

Replace `data/inventory.csv` with your own file, keeping these columns:

| Column | Description |
|---|---|
| `SKU` | Unique stock-keeping unit ID |
| `Product` | Product name |
| `Category` | Product category |
| `Supplier` | Supplier name |
| `Warehouse` | Storage location |
| `Quantity_In_Stock` | Current quantity on hand |
| `Reorder_Point` | Threshold that triggers a reorder |
| `Unit_Cost` | Cost per unit |
| `Unit_Price` | Selling price per unit |
| `Lead_Time_Days` | Supplier lead time in days |
| `Last_Restock_Date` | Date of last restock (YYYY-MM-DD) |
| `Monthly_Units_Sold` | Average units sold per month |

The app derives `Inventory_Value`, `Potential_Revenue`, and `Stock_Status` automatically — you don't need to include these.

## Tech Stack

- [Streamlit](https://streamlit.io/) — web app framework
- [Plotly Express](https://plotly.com/python/plotly-express/) — interactive charts
- [Pandas](https://pandas.pydata.org/) / [NumPy](https://numpy.org/) — data processing
