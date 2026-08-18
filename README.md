# 🍽️ GrandTable OS – Restaurant Order Record & Analytics System

**GrandTable OS** is a Streamlit-based restaurant order management and sales analytics application.
It helps restaurant staff manage customer orders, track sales, analyze business performance, and generate downloadable reports from a single dashboard.
📌 Project Overview

GrandTable OS provides a simple and user-friendly interface for managing restaurant order records.

The application allows users to:

* Add new customer orders
* View and filter existing orders
* Search orders easily
* Update order information
* Delete order records
* Track revenue and order performance
* Analyze food categories and top-selling items
* Generate daily and monthly reports
* Export data into Excel and CSV formats

✨ Key Features
📊 1. Dashboard

The dashboard provides a quick overview of restaurant performance.

It displays:

* 💰 Total Revenue
* 🧾 Total Orders
* 📦 Total Items Sold
* 💵 Average Order Value
* 📅 Today's Revenue
* ⭐ Highest Selling Item
* 💰 Top Revenue Food
* 📉 Lowest Selling Item

It also includes interactive visualizations for understanding sales performance.

➕ 2. Add Order

Users can easily create a new restaurant order.

Order details include:

* Customer Name
* Order Date
* Food Category
* Food Item
* Quantity
* Price Per Item
* Order Type
* Payment Mode
* Total Amount

The application automatically:

* Generates an Order ID
* Filters food items according to category
* Fills the item price automatically
* Calculates the total order amount
* Validates the entered information before saving

📋 3. View Orders

Users can view all recorded restaurant orders in a structured table.

Orders can be filtered by:

* Food Category
* Order Type
* Payment Mode
* Customer Name
* Food Item

This makes it easier to find and inspect specific records.

🔍 4. Search & Manage Orders

The system provides complete order management functionality.

Users can:

* 🔎 Search orders by Order ID
* 🔎 Search by Customer Name
* 🔎 Search by Food Item
* ✏️ Update existing orders
* 🗑️ Delete unwanted orders

📈 5. Analytics

The Analytics section provides deeper insights into restaurant sales.

It includes:

* Category-wise sales analysis
* Revenue share by category
* Monthly revenue trends
* Order type analysis
* Payment mode analysis
* Top-selling food items

Interactive charts make the data easier to understand.

📑 6. Reports & Downloads

Users can generate:

* 📆 Daily Summary Reports
* 🗓️ Monthly Summary Reports

The complete order data can also be exported as:

* 📊 Excel (`.xlsx`)
* 📄 CSV (`.csv`)

This makes the application useful for maintaining and sharing business records.

🛠️ Technologies Used

| Technology    | Purpose                               |
| ------------- | ------------------------------------- |
| 🐍 Python     | Application development               |
| 🎈 Streamlit  | Web application interface             |
| 🐼 Pandas     | Data processing and analysis          |
| 📊 Plotly     | Interactive charts and visualizations |
| 📗 Excel      | Data storage/report export            |
| 📄 CSV        | Data export                           |
| 🎨 Custom CSS | Application styling                   |


🗂️ Project Structure

text
GrandTable-OS/
│
├── app.py
├── database.py
├── analysis.py
├── utils.py
├── requirements.txt
├── README.md
└── data/
    └── orders.xlsx


 File Description

* **app.py** – Main Streamlit application
* **database.py** – Handles order database operations
* **analysis.py** – Performs sales calculations and analytics
* **utils.py** – Contains validation, charts, styling and export functions
* **requirements.txt** – Required Python libraries
* **README.md** – Project documentation

🚀 How to Run the Project

1. Clone the Repository

```bash
git clone https://github.com/your-username/GrandTable-OS.git
```

2. Open the Project Folder

```bash
cd GrandTable-OS
```

3. Install Required Libraries

```bash
pip install -r requirements.txt
```
 4. Run the Streamlit Application

```bash
streamlit run app.py
```

The application will open in your web browser.

📊 Main Modules

Dashboard

Provides an overview of restaurant sales and important KPIs.

Order Management

Allows users to add, view, search, update and delete restaurant orders.

Analytics

Provides category-wise, monthly, order-type and payment-mode analysis.

Reports

Generates daily/monthly summaries and allows Excel/CSV downloads.

💡 Use Cases

GrandTable OS can be useful for:

* 🍴 Small restaurants
* ☕ Cafes
* 🍕 Food outlets
* 🧾 Order record management
* 📊 Sales performance tracking
* 📈 Business analytics practice

🎯 Project Objective

The main objective of GrandTable OS is to create a simple restaurant management system that combines **order management with data analysis and visualization**.

The project demonstrates how Python, Streamlit, Pandas and Plotly can be used together to build an interactive business analytics application.

🔮 Future Improvements

Possible future improvements include:

* 👤 User login and authentication
* ☁️ Cloud database integration
* 📱 Mobile-friendly interface
* 📦 Inventory management
* 👨‍🍳 Kitchen order tracking
* 🧾 Invoice generation
* 📧 Automated report sharing
* ☁️ Online deployment

👩‍💻 Author

**Rimjhim Pandey**

BCA Student | Aspiring Data Analyst

Skills Used in This Project

`Python` • `Pandas` • `Streamlit` • `Plotly` • `Data Analysis` • `Data Visualization` • `Excel`

⭐ Project Highlights

> **GrandTable OS is not just an order management system — it combines restaurant order records, sales analytics, interactive dashboards, and report generation in one application.**

If you find this project useful, consider giving the repository a ⭐ on GitHub.

📌 Version

**v1.0.0**

**Built with Python + Streamlit**
