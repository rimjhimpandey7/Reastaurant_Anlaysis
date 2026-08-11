🍽️ GrandTable OS — Restaurant Order Record and Analysis System

A lightweight, web-based restaurant order management and sales analytics application built with **Python** and **Streamlit**. Instead of relying on a heavyweight commercial POS system or a traditional database server, it uses a simple **Excel workbook** as its data store — making it easy to set up, portable, and human-readable.

This project was developed as part of a **BCA Industrial Training** at Guru Kashi University.

Problem It Solves

Many small restaurants, dhabas, and cafes still record customer orders on paper or in loosely structured spreadsheets. This leads to:

- Manual, error-prone total calculations
- Difficulty searching past orders
- No easy way to answer business questions like *"which dish sells the most?"* or *"how is revenue trending?"*

GrandTable OS solves this by digitizing the order-taking process and automatically turning the data into actionable sales insights — without the cost and complexity of a full POS system.

✨ Features

- 📊 Dashboard– Real-time KPIs and charts (total revenue, total orders, average order value, top/lowest-selling items)
- ➕ Add Order– Simple, validated form to record new orders
- 📋 View Orders – Browse and filter all order records
- 🔍 Search & Manage – Search, edit, or delete specific orders
- 📈 Analytics – Category-wise, day-wise, month-wise, order-type-wise, and payment-mode-wise breakdowns
- 📥 Reports & Downloads** – Generate day-wise/month-wise reports and export data as Excel or CSV


🗂️ Order Data Fields

Each order record stores:

| Field | Description |
| Order ID | Auto-generated |
| Customer Name | Name of the customer |
| Order Date | Date of the order |
| Food Item | Item ordered |
| Category | Starters / Main Course / Beverages / Desserts |
| Quantity | Number of units ordered |
| Unit Price | Price per unit |
| Total Amount | Auto-calculated (Quantity × Unit Price) |
| Order Type | Dine In / Take Away / Delivery |
| Payment Mode | Cash / UPI / Card |


🛠️ Tech Stack

- Python – Core programming language
- Streamlit – Web application framework
- Pandas– Data analysis and manipulation
- Plotly – Interactive charts and visualizations
- openpyxl/ xlsxwriter– Excel file read/write


💾 Data Storage

Instead of a relational database (like MySQL or SQLite), all order data is stored in a single Excel workbook (`restaurant_orders.xlsx`) inside the `data/` folder. This keeps the system:

- Free of external database server setup
- Portable and easy to back up
- Human-readable — can be opened directly in Excel

> Best suited for a single small-to-medium restaurant outlet rather than a high-volume, multi-location chain.


Install dependencies
pip install -r requirements.txt

Run the application
streamlit run app.py

 📂 Project Scope

In scope:** Order creation, viewing, searching, filtering, updating, and deletion; automatic order ID/total calculation; KPI computation; category/daily/monthly/order-type/payment-mode analytics; Excel/CSV export.

Out of scope:** User authentication/login, online payment gateway integration, multi-branch support, Kitchen Order Ticket (KOT) generation.

🎓 About This Project

Developed as part of the six-week Industrial Training requirement of the **BCA programme**, this project provided hands-on experience with Python-based web development, Pandas-driven data analysis, and Plotly-based data visualization.

📄 License

This project is open source and available for educational use.
