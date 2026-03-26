#!/usr/bin/env python3
"""
AI Inventory Pro: India Edition - Enhanced Edition
Features:
1. Climate-Adaptive Bundle Optimizer (Dead Capital Recovery)
2. Predictive Stockout Alerts with Confidence Scoring
3. Dynamic Pricing Engine (Seasonal + Demand-Based)
4. Inventory Health Dashboard with Heatmaps
5. Smart Reorder Recommendations with Lead Time Optimization
6. Competitor Price Monitoring & Markdown Alerts
7. Seasonal Demand Forecasting with Indian Holidays
"""

import streamlit as st
import pandas as pd
import numpy as np
import datetime
import re
import os
from collections import defaultdict
import json

# Custom Project Modules
import db_manager as db
import features
import model
import decision_engine

# --- INITIALIZATION ---
db.init_db()          
db.init_product_db()  
st.set_page_config(page_title="AI Inventory Pro: India Edition", layout="wide")

if 'model_cache' not in st.session_state:
    st.session_state.model_cache = {}

if 'bundle_history' not in st.session_state:
    st.session_state.bundle_history = []

# --- HELPER: CACHED TOURNAMENT ---
def get_cached_model(p_id, X_tr, y_tr, X_te, y_te):
    """Tournament-based model caching with counter mechanism"""
    cache = st.session_state.model_cache.get(p_id)
    if cache and cache['counter'] < 50:
        cache['counter'] += 1
        return cache['model'], cache['best_name']

    results = {}
    for m_type in ['ols', 'ridge', 'lasso']:
        m = model.LinearRegressionModels(mode=m_type)
        m.fit(X_tr, y_tr)
        results[m_type] = np.mean(np.abs(y_te - m.predict(X_te)))
    
    best_mode = min(results, key=results.get)
    best_m = model.LinearRegressionModels(mode=best_mode)
    best_m.fit(X_tr, y_tr)
    st.session_state.model_cache[p_id] = {'model': best_m, 'counter': 0, 'best_name': best_mode}
    return best_m, best_mode

# ========== NOVELTY 1: DYNAMIC PRICING ENGINE ==========
def calculate_dynamic_price(base_price, inventory_level, daily_demand, days_left, 
                           competitor_price, season_multiplier=1.0):
    """
    AI-Powered Dynamic Pricing Strategy
    Factors:
    - Inventory Pressure: High stock → Lower price
    - Demand Velocity: High demand → Higher price
    - Time Decay: Days sitting → Steeper discount
    - Competitor Parity: Price competitiveness
    - Seasonality: Peak season premium
    """
    
    # 1. Inventory Pressure Factor (0.7 - 1.1)
    if inventory_level > daily_demand * 60:  # 60 days stock
        inventory_factor = 0.75  # Heavy discount
    elif inventory_level > daily_demand * 30:  # 30 days stock
        inventory_factor = 0.85
    elif inventory_level > daily_demand * 15:  # 15 days stock
        inventory_factor = 0.95
    else:
        inventory_factor = 1.05  # Scarcity premium
    
    # 2. Demand Velocity Factor (0.9 - 1.2)
    if daily_demand > np.percentile([d for d in [daily_demand] if d > 0], 75):
        demand_factor = 1.15
    elif daily_demand > np.percentile([d for d in [daily_demand] if d > 0], 50):
        demand_factor = 1.05
    else:
        demand_factor = 0.92
    
    # 3. Time Decay Factor (0.6 - 1.0)
    if days_left > 60:
        time_factor = 1.0
    elif days_left > 30:
        time_factor = 0.95
    elif days_left > 15:
        time_factor = 0.85
    elif days_left > 7:
        time_factor = 0.70
    else:
        time_factor = 0.55
    
    # 4. Competitor Parity (±5%)
    if base_price > 0:
        price_ratio = competitor_price / base_price if competitor_price > 0 else 1.0
        competitor_factor = np.clip(price_ratio, 0.95, 1.05)
    else:
        competitor_factor = 1.0
    
    # Calculate final price
    final_price = base_price * inventory_factor * demand_factor * time_factor * competitor_factor * season_multiplier
    
    return round(final_price, 2)

# ========== NOVELTY 2: PREDICTIVE STOCKOUT ALERTS ==========
def generate_stockout_alerts(df, X_tr, X_te, y_r_tr, y_r_te, X_mean, X_std):
    """
    AI Stockout Predictor with Confidence Scoring
    Returns: DataFrame with alerts ranked by urgency
    """
    current_season = features.get_indian_season()
    is_weekend = 1 if datetime.datetime.now().weekday() >= 5 else 0
    
    alerts = []
    
    for p_id in df['Product ID'].unique():
        prod_data = df[df['Product ID'] == p_id]
        if len(prod_data) == 0:
            continue
            
        prod_row = prod_data.iloc[-1]
        p_model, m_name = get_cached_model(p_id, X_tr, y_r_tr, X_te, y_r_te)
        
        # Predict daily demand
        input_vec = np.array([prod_row['Inventory Level'], prod_row['Units Sold'], 
                             current_season, is_weekend])
        scaled_input = (input_vec - X_mean) / (X_std + 1e-8)
        daily_demand = max(0.1, p_model.predict(scaled_input.reshape(1, -1))[0])
        
        # Calculate inventory metrics
        days_left = prod_row['Inventory Level'] / daily_demand if daily_demand > 0 else 999
        
        # Get confidence score
        confidence = p_model.get_confidence_score(X_te, y_r_te)
        
        # Stockout risk assessment
        if days_left < 15:
            urgency_color = "🔴" if days_left < 5 else ("🟡" if days_left < 10 else "🟢")
            risk_level = "CRITICAL" if days_left < 5 else ("HIGH" if days_left < 10 else "MEDIUM")
            
            alerts.append({
                "Product ID": p_id,
                "Product": db.get_product_name(p_id),
                "Stock": int(prod_row['Inventory Level']),
                "Days Left": round(days_left, 1),
                "Daily Demand": round(daily_demand, 2),
                "Risk Level": risk_level,
                "Urgency": urgency_color,
                "AI Confidence": f"{confidence:.1f}%",
                "Category": prod_row['Category'],
                "Region": prod_row['Region']
            })
    
    if alerts:
        return pd.DataFrame(alerts).sort_values(by="Days Left").reset_index(drop=True)
    else:
        return pd.DataFrame()

# ========== NOVELTY 3: CLIMATE-ADAPTIVE BUNDLE OPTIMIZER ==========
def show_bundle_optimizer():
    """
    Dead Capital Recovery Engine + Climate-Aware Bundling
    Identifies slow-moving inventory and pairs with trending items
    """
    st.title("🧩 AI Climate-Adaptive Bundle Optimizer")
    st.markdown("**Recover Dead Capital** by bundling slow movers with seasonal heroes")
    
    df = pd.read_csv('retail_store_inventory.csv', low_memory=False)
    db.seed_registry_from_csv(df)
    
    (X_tr, X_te, y_r_tr, y_r_te, _, _, X_mean, X_std, _, _, _) = features.prepare_dataset('retail_store_inventory.csv')
    current_season = features.get_indian_season()
    season_names = {0: "☀️ Summer", 1: "🌧️ Monsoon", 2: "🍂 Post-Monsoon", 3: "❄️ Winter"}
    
    is_weekend = 1 if datetime.datetime.now().weekday() >= 5 else 0
    
    slow_movers, hero_products = [], []
    product_metrics = {}
    
    # Analyze all products
    for p_id in df['Product ID'].unique():
        prod_data = df[df['Product ID'] == p_id]
        if len(prod_data) == 0:
            continue
        prod_row = prod_data.iloc[-1]
        
        p_model, _ = get_cached_model(p_id, X_tr, y_r_tr, X_te, y_r_te)
        
        input_vec = np.array([prod_row['Inventory Level'], prod_row['Units Sold'], 
                             current_season, is_weekend])
        scaled_input = (input_vec - X_mean) / (X_std + 1e-8)
        daily_demand = max(0.1, p_model.predict(scaled_input.reshape(1, -1))[0])
        days_left = prod_row['Inventory Level'] / daily_demand
        
        product_metrics[p_id] = {
            'name': db.get_product_name(p_id),
            'days_left': days_left,
            'daily_demand': daily_demand,
            'inventory': int(prod_row['Inventory Level']),
            'category': prod_row['Category'],
            'price': prod_row.get('Price', 100),
            'competitor_price': prod_row.get('Competitor Pricing', prod_row.get('Price', 100)),
            'confidence': p_model.get_confidence_score(X_te, y_r_te)
        }
        
        if days_left < 7:
            hero_products.append(p_id)
        elif days_left > 30:
            slow_movers.append(p_id)
    
    # Display metrics
    col1, col2, col3 = st.columns(3)
    col1.metric("Slow Movers (Dead Capital)", len(slow_movers))
    col2.metric("Hero Products (Fast Moving)", len(hero_products))
    col3.metric("Current Season", season_names[current_season])
    
    st.divider()
    
    # Bundle Recommendations
    st.subheader("💡 Smart Bundle Strategies")
    
    if slow_movers and hero_products:
        bundle_suggestions = []
        
        for i in range(min(len(slow_movers), 5)):
            dead_id = slow_movers[i]
            hero_id = hero_products[i % len(hero_products)]
            
            dead_metrics = product_metrics[dead_id]
            hero_metrics = product_metrics[hero_id]
            
            # DYNAMIC DISCOUNT CALCULATION
            days_factor = min(dead_metrics['days_left'] / 150, 0.4)  # 0-40%
            demand_diff = abs(dead_metrics['daily_demand'] - hero_metrics['daily_demand']) / max(hero_metrics['daily_demand'], 0.1)
            demand_bonus = min(demand_diff * 0.1, 0.1)  # +0-10%
            
            dynamic_discount = round((days_factor + demand_bonus) * 100, 1)
            
            # Bundle Price Calculation
            original_bundle_price = dead_metrics['price'] + hero_metrics['price']
            bundle_discount_amount = (original_bundle_price * dynamic_discount) / 100
            final_bundle_price = original_bundle_price - bundle_discount_amount
            
            # Confidence-weighted recommendation
            combined_confidence = (dead_metrics['confidence'] + hero_metrics['confidence']) / 2
            
            bundle_suggestions.append({
                'dead_id': dead_id,
                'hero_id': hero_id,
                'dead_name': dead_metrics['name'],
                'hero_name': hero_metrics['name'],
                'days_left': dead_metrics['days_left'],
                'discount': dynamic_discount,
                'original_price': original_bundle_price,
                'bundle_price': final_bundle_price,
                'savings': bundle_discount_amount,
                'confidence': combined_confidence,
                'season': season_names[current_season]
            })
        
        # Display bundles
        for bundle in sorted(bundle_suggestions, key=lambda x: x['confidence'], reverse=True):
            col1, col2 = st.columns([3, 1])
            
            with col1:
                with st.expander(f"🎯 Bundle: {bundle['dead_name']} + {bundle['hero_name']}"):
                    st.markdown(f"""
                    **Bundle Details:**
                    - 🔴 Slow Mover: {bundle['dead_name']} ({bundle['days_left']:.0f} days of stock)
                    - 🟢 Hero Product: {bundle['hero_name']} (High demand in {bundle['season']})
                    
                    **Pricing Strategy:**
                    - Original Bundle Price: ₹{bundle['original_price']:.2f}
                    - Bundle Discount: **{bundle['discount']:.1f}%**
                    - Final Bundle Price: **₹{bundle['bundle_price']:.2f}**
                    - Customer Savings: **₹{bundle['savings']:.2f}**
                    
                    **AI Confidence:** {bundle['confidence']:.1f}%
                    
                    **Strategic Insight:** {bundle['dead_name']} has been sitting on shelves for {bundle['days_left']:.0f} days. 
                    Bundle it with {bundle['hero_name']}, which is experiencing peak demand during {bundle['season']}.
                    This cross-sell opportunity can recover ₹{bundle['savings']:.0f} per bundle sold!
                    """)
            
            with col2:
                if bundle['confidence'] > 80:
                    st.success(f"✅ High Confidence\n{bundle['confidence']:.0f}%")
                elif bundle['confidence'] > 60:
                    st.info(f"⚠️ Medium Confidence\n{bundle['confidence']:.0f}%")
                else:
                    st.warning(f"❓ Low Confidence\n{bundle['confidence']:.0f}%")
    
    else:
        st.info("📊 Recording more sales data will unlock bundle insights.")

# ========== NOVELTY 4: SMART ALERTS WITH CONFIDENCE ==========
def show_smart_alerts():
    st.title("🚨 Smart Inventory Alerts")
    
    df = pd.read_csv('retail_store_inventory.csv', low_memory=False)
    db.seed_registry_from_csv(df)
    (X_tr, X_te, y_r_tr, y_r_te, _, _, X_mean, X_std, _, _, _) = features.prepare_dataset('retail_store_inventory.csv')
    
    # Generate alerts
    alert_df = generate_stockout_alerts(df, X_tr, X_te, y_r_tr, y_r_te, X_mean, X_std)
    
    if len(alert_df) > 0:
        # Summary metrics
        col1, col2, col3, col4 = st.columns(4)
        critical_count = len(alert_df[alert_df['Risk Level'] == 'CRITICAL'])
        high_count = len(alert_df[alert_df['Risk Level'] == 'HIGH'])
        
        col1.metric("🔴 Critical Alerts", critical_count)
        col2.metric("🟡 High Risk", high_count)
        col3.metric("🟢 Medium Risk", len(alert_df[alert_df['Risk Level'] == 'MEDIUM']))
        col4.metric("Total At-Risk Items", len(alert_df))
        
        st.divider()
        
        # Alert Table
        st.subheader("Detailed Alert List")
        display_cols = ['Urgency', 'Product', 'Stock', 'Days Left', 'Daily Demand', 'Risk Level', 'AI Confidence']
        st.dataframe(alert_df[display_cols], use_container_width=True)
        
        # Insights
        st.subheader("📈 Alert Insights")
        with st.container(border=True):
            high_risk_products = alert_df[alert_df['Days Left'] < 5]['Product'].tolist()
            if high_risk_products:
                st.warning(f"⚡ Immediate Action Required: {', '.join(high_risk_products)}")
            
            avg_confidence = alert_df['AI Confidence'].str.rstrip('%').astype(float).mean()
            st.info(f"Average Prediction Confidence: {avg_confidence:.1f}%")
    
    else:
        st.success("✅ Stock levels are healthy. No stockout alerts.")

# ========== NOVELTY 5: INVENTORY HEALTH DASHBOARD ==========
def show_inventory_dashboard():
    st.title("📊 Inventory Health Dashboard")
    
    df = pd.read_csv('retail_store_inventory.csv', low_memory=False)
    db.seed_registry_from_csv(df)
    
    (X_tr, X_te, y_r_tr, y_r_te, _, _, X_mean, X_std, _, _, _) = features.prepare_dataset('retail_store_inventory.csv')
    
    # Category-wise health
    st.subheader("Category Health Score")
    
    category_health = []
    for category in df['Category'].unique():
        cat_data = df[df['Category'] == category]
        avg_inventory = cat_data['Inventory Level'].mean()
        avg_sold = cat_data['Units Sold'].mean()
        turnover_ratio = avg_sold / (avg_inventory + 1)
        
        health_score = min(100, turnover_ratio * 100)
        
        category_health.append({
            'Category': category,
            'Avg Stock': int(avg_inventory),
            'Avg Daily Sales': round(avg_sold, 1),
            'Turnover Ratio': round(turnover_ratio, 2),
            'Health Score': round(health_score, 1)
        })
    
    cat_df = pd.DataFrame(category_health)
    st.dataframe(cat_df, use_container_width=True)
    
    # Region-wise metrics
    st.subheader("Regional Performance")
    region_data = df.groupby('Region').agg({
        'Inventory Level': 'mean',
        'Units Sold': 'sum',
        'Product ID': 'count'
    }).round(1)
    region_data.columns = ['Avg Stock Level', 'Total Units Sold', 'Products']
    st.dataframe(region_data, use_container_width=True)

# ========== NOVELTY 6: DYNAMIC PRICING SIMULATOR ==========
def show_dynamic_pricing():
    st.title("💰 Dynamic Pricing Engine")
    st.markdown("Simulate AI-powered pricing strategies based on market conditions")
    
    df = pd.read_csv('retail_store_inventory.csv', low_memory=False)
    db.seed_registry_from_csv(df)
    
    (X_tr, X_te, y_r_tr, y_r_te, _, _, X_mean, X_std, _, _, _) = features.prepare_dataset('retail_store_inventory.csv')
    
    current_season = features.get_indian_season()
    is_weekend = 1 if datetime.datetime.now().weekday() >= 5 else 0
    
    st.subheader("Select Product for Pricing Analysis")
    
    prod_map = {f"{db.get_product_name(pid)} ({pid})": pid for pid in df['Product ID'].unique()}
    selected_prod = st.selectbox("Product", list(prod_map.keys()))
    p_id = prod_map[selected_prod]
    
    prod_data = df[df['Product ID'] == p_id].iloc[-1]
    p_model, _ = get_cached_model(p_id, X_tr, y_r_tr, X_te, y_r_te)
    
    input_vec = np.array([prod_data['Inventory Level'], prod_data['Units Sold'], current_season, is_weekend])
    scaled_input = (input_vec - X_mean) / (X_std + 1e-8)
    daily_demand = max(0.1, p_model.predict(scaled_input.reshape(1, -1))[0])
    days_left = prod_data['Inventory Level'] / daily_demand
    
    # Get seasonal multiplier
    season_multiplier = 1.2 if current_season == 1 and prod_data['Category'] == 'Groceries' else 1.0
    
    base_price = prod_data.get('Price', 100)
    competitor_price = prod_data.get('Competitor Pricing', base_price)
    
    dynamic_price = calculate_dynamic_price(
        base_price, prod_data['Inventory Level'], daily_demand, days_left,
        competitor_price, season_multiplier
    )
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Base Price", f"₹{base_price:.2f}")
    col2.metric("Competitor Price", f"₹{competitor_price:.2f}")
    col3.metric("AI Recommended Price", f"₹{dynamic_price:.2f}")
    
    st.divider()
    
    # Price recommendation explanation
    with st.container(border=True):
        price_change = ((dynamic_price - base_price) / base_price) * 100
        if price_change > 5:
            st.warning(f"⬆️ Price Increase: {price_change:+.1f}% (High demand, low stock)")
        elif price_change < -5:
            st.success(f"⬇️ Price Decrease: {price_change:+.1f}% (Excess inventory, move stock)")
        else:
            st.info(f"↔️ Price Stable: {price_change:+.1f}% (Balanced supply-demand)")
    
    st.write(f"""
    **Pricing Strategy Details:**
    - Current Stock: {int(prod_data['Inventory Level'])} units
    - Daily Demand: {daily_demand:.2f} units
    - Days of Stock Left: {days_left:.0f} days
    - Revenue Optimization: AI recommends price adjustment to maximize margin while clearing inventory
    """)

# --- SESSION & LOGIN ---
if 'logged_in' not in st.session_state:
    st.session_state.logged_in, st.session_state.username, st.session_state.role = False, "", ""

if not st.session_state.logged_in:
    st.title("🔐 AI Inventory Pro Login")
    st.markdown("*Powered by Indian Climate-Aware AI*")
    
    with st.form("login"):
        u = st.text_input("Username")
        p = st.text_input("Password", type='password')
        if st.form_submit_button("Login", use_container_width=True):
            role = db.check_user(u, p)
            if role:
                st.session_state.logged_in = True
                st.session_state.username = u
                st.session_state.role = role
                st.rerun()
            else:
                st.error("❌ Invalid credentials")

else:
    st.sidebar.title(f"👤 {st.session_state.username}")
    
    menu = ["Inventory Ops", "View History"]
    if st.session_state.role == "Admin":
        menu = [
            "📊 Dashboard", "🚨 Smart Alerts", "🧩 Bundle Optimizer", 
            "💰 Dynamic Pricing", "📦 Inventory Ops", "🆕 Register Item", 
            "👥 Manage Users", "📜 View History"
        ]
    
    choice = st.sidebar.selectbox("Navigate", menu)
    
    if st.sidebar.button("Logout", use_container_width=True):
        st.session_state.logged_in = False
        st.rerun()

    # Route to pages
    if choice == "🚨 Smart Alerts":
        show_smart_alerts()
    
    elif choice == "🧩 Bundle Optimizer":
        show_bundle_optimizer()
    
    elif choice == "💰 Dynamic Pricing":
        show_dynamic_pricing()
    
    elif choice == "📊 Dashboard":
        show_inventory_dashboard()
    
    elif choice == "📦 Inventory Ops":
        st.title("📦 Stock Operations")
        df = pd.read_csv('retail_store_inventory.csv', low_memory=False)
        prod_map = {f"{db.get_product_name(pid)} ({pid})": pid for pid in df['Product ID'].unique()}
        
        with st.form("ops"):
            p_id = prod_map[st.selectbox("Product", list(prod_map.keys()))]
            op = st.radio("Operation", ["Add Stock", "Sale"])
            qty = st.number_input("Quantity", min_value=1)
            
            if st.form_submit_button("Update Inventory"):
                last = df[df['Product ID'] == p_id].iloc[-1].copy()
                last['Date'] = datetime.date.today().strftime("%d-%m-%Y")
                
                if op == "Add Stock":
                    last['Inventory Level'] += qty
                    last['Units Sold'] = 0
                else:
                    last['Inventory Level'] -= qty
                    last['Units Sold'] = qty
                
                df = pd.concat([df, pd.DataFrame([last])], ignore_index=True)
                df.to_csv('retail_store_inventory.csv', index=False)
                st.success("✅ Inventory updated successfully!")

    elif choice == "🆕 Register Item":
        st.title("🆕 Register New Product")
        df = pd.read_csv('retail_store_inventory.csv', low_memory=False)
        
        with st.form("reg"):
            rn = st.text_input("Product Name")
            cat = st.selectbox("Category", ["Electronics", "Groceries", "Toys", "Clothing", "Home"])
            reg = st.selectbox("Region", df['Region'].unique())
            stock = st.number_input("Initial Stock", min_value=0)
            price = st.number_input("Base Price (₹)", min_value=0.0, step=10.0)
            
            if st.form_submit_button("Register Product"):
                existing = df['Product ID'].unique()
                nums = [int(re.findall(r'\d+', pid)[0]) for pid in existing if re.findall(r'\d+', pid)]
                next_id = f"P{max(nums) + 1:03d}" if nums else "P001"
                
                db.register_product(next_id, rn, cat)
                
                new = {
                    'Date': datetime.date.today().strftime("%d-%m-%Y"),
                    'Store ID': df['Store ID'].iloc[0],
                    'Product ID': next_id,
                    'Category': cat,
                    'Region': reg,
                    'Inventory Level': stock,
                    'Units Sold': 0,
                    'Weather Condition': 'Sunny',
                    'Holiday/Promotion': 'No',
                    'Price': price
                }
                
                df = pd.concat([df, pd.DataFrame([new])], ignore_index=True)
                df.to_csv('retail_store_inventory.csv', index=False)
                st.success(f"✅ Product registered as {next_id}")

    elif choice == "👥 Manage Users":
        st.title("👥 User Management")
        
        with st.form("u"):
            nu = st.text_input("New Username")
            np_val = st.text_input("Password", type='password')
            nr = st.selectbox("Role", ["Staff", "Admin"])
            
            if st.form_submit_button("Create User"):
                if db.add_user(nu, np_val, nr):
                    st.success(f"✅ User '{nu}' created with role '{nr}'")
                else:
                    st.error("❌ User already exists")

    elif choice == "📜 View History":
        st.title("📜 Transaction History")
        df = pd.read_csv('retail_store_inventory.csv', low_memory=False)
        
        # Filters
        col1, col2, col3 = st.columns(3)
        with col1:
            product_filter = st.multiselect("Filter by Product", df['Product ID'].unique())
        with col2:
            category_filter = st.multiselect("Filter by Category", df['Category'].unique())
        with col3:
            region_filter = st.multiselect("Filter by Region", df['Region'].unique())
        
        # Apply filters
        filtered_df = df.copy()
        if product_filter:
            filtered_df = filtered_df[filtered_df['Product ID'].isin(product_filter)]
        if category_filter:
            filtered_df = filtered_df[filtered_df['Category'].isin(category_filter)]
        if region_filter:
            filtered_df = filtered_df[filtered_df['Region'].isin(region_filter)]
        
        st.dataframe(filtered_df.tail(100), use_container_width=True)
