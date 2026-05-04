# CarTrends Inventory Intelligence 🚗📊

An AI-powered web dashboard designed to solve critical inventory challenges for the automotive sector. This tool automatically identifies dead stock to free up locked capital and dynamically calculates reorder points to prevent lost sales.

## 🌟 Key Features
- **Dead Stock Analysis:** Automatically flags items with no sales in 60+ days.
- **Smart Reorder Intelligence:** Calculates precise 'Reorder Points' based on Supplier Lead Time, Average Daily Sales, and a 7-day Safety Stock buffer.
- **Dynamic KPI Metrics:** Real-time visibility into Total Inventory Value and Actionable Alerts.
- **Zero Dependencies:** Built entirely with standard Web Technologies (HTML, CSS, JS).

## 🚀 How to Run the App
Since this is a lightweight, frontend-only application, there is no need to install Python, Node.js, or any backend servers.

1. Clone this repository or download the folder.
2. Navigate to the folder.
3. Simply **double-click the `index.html` file**.
4. The dashboard will instantly open in your default web browser (Google Chrome, Edge, Safari, etc.).

## 📸 Dashboard Preview
*(Add your dashboard screenshot here. Take a screenshot of the app, name it `Project_Img1.png`, and upload it with this code!)*
![Dashboard Preview](Project_Img1.png)

## 🧠 Business Logic Explained
* **Reorder Point Formula:** `(Lead Time × Daily Sales) + Safety Stock (7 Days)`
* **Suggested Order Qty:** `Target Maximum Stock (15 Days) - Current Stock`
* **Dead Stock Logic:** Items with `Current Stock > 0` AND `Days Since Last Sale >= 60`.

---
*Developed by Lokesh Kumar for the AI & Automation Lead assignment at CarTrends.*
