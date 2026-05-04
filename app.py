import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import datetime, timedelta

# Set page configuration for a modern look
st.set_page_config(page_title="CarTrends Inventory Intelligence", page_icon="🚘", layout="wide")

# --- CUSTOM CSS FOR BEAUTIFUL UI ---
st.markdown("""
    <style>
    .main {
        background-color: #f4f6f9;
    }
    .stMetric {
        background-color: white;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    h1, h2, h3 {
        color: #1e3a8a;
        font-family: 'Inter', sans-serif;
    }
    .alert-box {
        padding: 10px;
        border-radius: 5px;
        margin-bottom: 10px;
    }
    .alert-danger { background-color: #ffebee; color: #c62828; border-left: 5px solid #c62828; }
    .alert-warning { background-color: #fff3e0; color: #ef6c00; border-left: 5px solid #ef6c00; }
    .alert-success { background-color: #e8f5e9; color: #2e7d32; border-left: 5px solid #2e7d32; }
    </style>
""", unsafe_allow_html=True)

# --- HEADER ---
col1, col2 = st.columns([1, 5])
with col1:
    st.image("https://cdn-icons-png.flaticon.com/512/3202/3202926.png", width=80) # Generic car icon
with col2:
    st.title("CarTrends Inventory Intelligence")
    st.markdown("**AI-Powered Dashboard to Identify Dead Stock & Optimize Reorders**")

st.markdown("---")

# --- MOCK DATA GENERATION ---
@st.cache_data
def load_mock_data():
    np.random.seed(42)
    categories = ['Tyres', 'Engine Oils', 'Brake Pads', 'Batteries', 'Wiper Blades', 'Car Mats']
    data = []
    
    for i in range(1, 101):
        cat = np.random.choice(categories)
        stock = np.random.randint(0, 150)
        
        # Simulate some logic: some items sell fast, some don't
        if cat in ['Engine Oils', 'Wiper Blades']:
            days_since_sale = np.random.randint(0, 30)
            avg_daily_sales = np.random.uniform(1.0, 5.0)
        else:
            days_since_sale = np.random.randint(5, 120)
            avg_daily_sales = np.random.uniform(0.1, 2.0)
            
        unit_price = np.random.randint(500, 15000)
        lead_time = np.random.randint(2, 15) # days to arrive after ordering
        
        # Dead stock simulation logic
        if np.random.random() > 0.8: 
            days_since_sale = np.random.randint(60, 200) # Force some dead stock
            avg_daily_sales = 0.0
            stock = np.random.randint(20, 100) # Stock sitting idle
            
        data.append({
            'Product ID': f"CT-{1000+i}",
            'Category': cat,
            'Product Name': f"{cat} - Model {chr(65+np.random.randint(0,26))}{np.random.randint(10,99)}",
            'Current Stock': stock,
            'Unit Price (₹)': unit_price,
            'Days Since Last Sale': days_since_sale,
            'Avg Daily Sales': round(avg_daily_sales, 1),
            'Lead Time (Days)': lead_time
        })
        
    df = pd.DataFrame(data)
    
    # Calculate Total Value
    df['Total Value (₹)'] = df['Current Stock'] * df['Unit Price (₹)']
    
    # Calculate Reorder Point = (Lead Time * Avg Daily Sales) + Safety Stock (7 days of sales)
    df['Reorder Point'] = np.ceil((df['Lead Time (Days)'] * df['Avg Daily Sales']) + (7 * df['Avg Daily Sales']))
    
    return df

df = load_mock_data()

# --- INTELLIGENCE LOGIC ---
# Dead Stock: Stock > 0 AND No sales in last 60 days
dead_stock_df = df[(df['Current Stock'] > 0) & (df['Days Since Last Sale'] >= 60)].copy()

# Reorder Required: Current Stock <= Reorder Point AND Avg Daily Sales > 0
reorder_df = df[(df['Current Stock'] <= df['Reorder Point']) & (df['Avg Daily Sales'] > 0)].copy()

# --- KPI METRICS ---
col_k1, col_k2, col_k3, col_k4 = st.columns(4)
with col_k1:
    st.metric(label="Total Inventory Items", value=len(df), delta=None)
with col_k2:
    total_val = f"₹ {df['Total Value (₹)'].sum():,.0f}"
    st.metric(label="Total Inventory Value", value=total_val)
with col_k3:
    st.metric(label="⚠️ Dead Stock Items", value=len(dead_stock_df), delta="- Needs Action", delta_color="inverse")
with col_k4:
    st.metric(label="🛒 Items to Reorder", value=len(reorder_df), delta="Low Stock", delta_color="off")

st.markdown("<br>", unsafe_allow_html=True)

# --- MAIN DASHBOARD AREA ---
tab1, tab2, tab3 = st.tabs(["🔴 Dead Stock Analysis", "🟢 Reorder Intelligence", "📊 Full Inventory Overview"])

with tab1:
    st.markdown("### Dead Stock (No sales in 60+ days)")
    st.markdown("<div class='alert-danger'><b>Alert:</b> These items are locking up capital and depreciating in value. Consider discounts, bundling, or returning to vendor.</div>", unsafe_allow_html=True)
    
    col_d1, col_d2 = st.columns([2, 1])
    with col_d1:
        st.dataframe(dead_stock_df[['Product ID', 'Product Name', 'Category', 'Current Stock', 'Days Since Last Sale', 'Total Value (₹)']].sort_values('Days Since Last Sale', ascending=False), use_container_width=True)
    with col_d2:
        if not dead_stock_df.empty:
            fig1 = px.pie(dead_stock_df, values='Total Value (₹)', names='Category', title='Dead Stock Capital Locked by Category', hole=0.4, color_discrete_sequence=px.colors.sequential.Reds_r)
            fig1.update_layout(margin=dict(t=30, b=0, l=0, r=0))
            st.plotly_chart(fig1, use_container_width=True)
            
            st.markdown(f"**Total Capital Locked:** ₹{dead_stock_df['Total Value (₹)'].sum():,.0f}")

with tab2:
    st.markdown("### Smart Reorder Suggestions")
    st.markdown("<div class='alert-warning'><b>Action Required:</b> Items below safe stock levels based on sales velocity and lead time.</div>", unsafe_allow_html=True)
    
    if not reorder_df.empty:
        # Calculate suggested reorder qty (Target stock = Reorder Point + 15 days of sales)
        reorder_df['Suggested Reorder Qty'] = np.ceil(reorder_df['Reorder Point'] + (15 * reorder_df['Avg Daily Sales']) - reorder_df['Current Stock'])
        
        st.dataframe(
            reorder_df[['Product ID', 'Product Name', 'Current Stock', 'Reorder Point', 'Lead Time (Days)', 'Suggested Reorder Qty']]
            .sort_values('Suggested Reorder Qty', ascending=False)
            .style.apply(lambda x: ['background: #ffebee' if v <= x['Reorder Point'] else '' for v in x], subset=['Current Stock']),
            use_container_width=True
        )
        
        # Action button to simulate automation
        if st.button("🚀 Auto-Generate Vendor Purchase Orders (Simulated)"):
            st.success("Successfully generated and emailed 12 Purchase Orders to vendors!")
            st.balloons()
    else:
        st.markdown("<div class='alert-success'>All fast-moving items are adequately stocked!</div>", unsafe_allow_html=True)

with tab3:
    st.markdown("### Complete Inventory Database")
    
    # Filters
    col_f1, col_f2 = st.columns(2)
    with col_f1:
        cat_filter = st.multiselect("Filter by Category", options=df['Category'].unique(), default=df['Category'].unique())
    with col_f2:
        search_term = st.text_input("Search Product Name")
        
    filtered_df = df[df['Category'].isin(cat_filter)]
    if search_term:
        filtered_df = filtered_df[filtered_df['Product Name'].str.contains(search_term, case=False)]
        
    st.dataframe(filtered_df, use_container_width=True)

# --- FOOTER ---
st.markdown("---")
st.markdown("*Built by a candidate for the AI & Automation Lead role at CarTrends.*")
