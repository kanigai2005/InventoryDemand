#!/usr/bin/env python3
"""
Decision Engine Module
Implements intelligent inventory decision-making:
- Reorder Point (ROP) & Reorder Quantity (ROQ) calculation
- Economic Order Quantity (EOQ)
- Lead time optimization
- Safety stock calculation
- Multi-objective optimization
"""

import numpy as np
from scipy.optimize import minimize

# ========== NOVELTY 1: MULTI-FACTOR REORDER POINT ==========
def calculate_rop(daily_demand, lead_time=3, safety_stock_multiplier=1.0, 
                  demand_volatility=0.1, service_level=0.95):
    """
    NOVELTY: Advanced Reorder Point Calculation
    
    Formula: ROP = (D × LT) + Safety Stock
    
    Where:
    - D: Daily demand
    - LT: Lead time (days)
    - Safety Stock: Accounts for demand variance & supply uncertainty
    
    Parameters:
    - daily_demand: Average units sold per day
    - lead_time: Days to receive new stock (default: 3)
    - safety_stock_multiplier: Risk tolerance (1.0 = standard, 1.5 = conservative)
    - demand_volatility: Coefficient of variation in demand
    - service_level: Target fill rate (0-1)
    """
    
    # Base ROP: Demand during lead time
    base_rop = daily_demand * lead_time
    
    # Safety stock calculation using service level
    # Z-score for desired service level
    z_score = {
        0.85: 1.04,
        0.90: 1.28,
        0.95: 1.645,
        0.99: 2.33
    }.get(service_level, 1.645)
    
    # Standard deviation of demand during lead time
    demand_std = daily_demand * demand_volatility * np.sqrt(lead_time)
    
    # Safety stock
    safety_stock = z_score * demand_std * safety_stock_multiplier
    
    # Final ROP
    rop = base_rop + safety_stock
    
    return round(max(rop, 0), 2)

# ========== NOVELTY 2: ECONOMIC ORDER QUANTITY ==========
def calculate_eoq(annual_demand, order_cost=50, holding_cost=5):
    """
    NOVELTY: Economic Order Quantity
    
    Finds optimal order quantity that minimizes total inventory cost
    
    Formula: EOQ = sqrt((2 × D × S) / H)
    
    Where:
    - D: Annual demand
    - S: Order cost per order
    - H: Holding cost per unit per year
    
    This balances:
    - Ordering costs (decrease with larger orders)
    - Holding costs (increase with larger orders)
    """
    
    if holding_cost <= 0 or order_cost <= 0 or annual_demand <= 0:
        return 0
    
    eoq = np.sqrt((2 * annual_demand * order_cost) / holding_cost)
    
    return round(eoq, 2)

# ========== NOVELTY 3: ABC INVENTORY CLASSIFICATION ==========
def classify_inventory_abc(products_data):
    """
    NOVELTY: ABC Classification
    
    Classifies products by importance:
    - A: High-value, high-frequency (80% of revenue, 20% of items)
    - B: Medium-value (15% of revenue, 30% of items)
    - C: Low-value, low-frequency (5% of revenue, 50% of items)
    
    Enables differentiated inventory strategies per class
    """
    
    # Calculate annual revenue per product
    products_data['annual_revenue'] = (
        products_data['daily_demand'] * 365 * products_data['unit_price']
    )
    
    # Sort by annual revenue
    products_sorted = products_data.sort_values('annual_revenue', ascending=False)
    total_revenue = products_sorted['annual_revenue'].sum()
    
    # Calculate cumulative percentage
    products_sorted['cumulative_pct'] = (
        products_sorted['annual_revenue'].cumsum() / total_revenue * 100
    )
    
    # Classify
    def get_class(cumulative_pct):
        if cumulative_pct <= 80:
            return 'A'
        elif cumulative_pct <= 95:
            return 'B'
        else:
            return 'C'
    
    products_sorted['class'] = products_sorted['cumulative_pct'].apply(get_class)
    
    return products_sorted[['product_id', 'daily_demand', 'unit_price', 
                           'annual_revenue', 'cumulative_pct', 'class']]

# ========== NOVELTY 4: DYNAMIC SAFETY STOCK ==========
def calculate_dynamic_safety_stock(daily_demand, lead_time, 
                                  demand_std, supply_std, 
                                  service_level=0.95, cost_of_stockout=100):
    """
    NOVELTY: Dynamic Safety Stock Optimization
    
    Balances:
    - Cost of holding excess inventory
    - Cost of stockouts (lost sales, customer dissatisfaction)
    
    Adjusts based on:
    - Demand variability
    - Supply chain reliability
    - Product profitability
    """
    
    # Z-score for service level
    z_scores = {0.85: 1.04, 0.90: 1.28, 0.95: 1.645, 0.99: 2.33}
    z = z_scores.get(service_level, 1.645)
    
    # Combined uncertainty (demand + supply)
    total_std = np.sqrt((demand_std * lead_time) ** 2 + (daily_demand * supply_std) ** 2)
    
    # Base safety stock
    base_ss = z * total_std
    
    # Adjust for cost trade-off
    # Higher stockout cost -> larger safety stock
    cost_multiplier = min(1 + (cost_of_stockout / 1000), 2.0)
    
    safety_stock = base_ss * cost_multiplier
    
    return round(safety_stock, 2)

# ========== NOVELTY 5: LEAD TIME OPTIMIZATION ==========
def optimize_lead_time(supplier_options):
    """
    NOVELTY: Supplier Lead Time Optimization
    
    Evaluates trade-offs between:
    - Faster delivery (higher cost, lower safety stock)
    - Slower delivery (lower cost, higher safety stock)
    
    Recommends optimal supplier based on total cost
    
    Parameters:
    supplier_options: List of dicts with keys:
    - 'name', 'lead_time', 'unit_price', 'order_cost', 'reliability'
    """
    
    results = []
    
    for supplier in supplier_options:
        lead_time = supplier['lead_time']
        unit_price = supplier['unit_price']
        order_cost = supplier['order_cost']
        reliability = supplier.get('reliability', 0.95)  # 0-1
        
        # Calculate costs (assuming annual demand = 1000 units)
        annual_demand = 1000
        daily_demand = annual_demand / 365
        demand_std = daily_demand * 0.2  # Assume 20% CV
        
        # EOQ
        eoq = calculate_eoq(annual_demand, order_cost, unit_price * 0.2)
        
        # ROP
        rop = calculate_rop(daily_demand, lead_time, 
                          demand_volatility=0.2, service_level=0.95)
        
        # Annual holding cost
        holding_cost = (eoq / 2 + rop) * unit_price * 0.2
        
        # Ordering cost
        num_orders = annual_demand / max(eoq, 1)
        ordering_cost = num_orders * order_cost
        
        # Unreliability penalty (cost of potential stockouts)
        unreliability_penalty = (1 - reliability) * 500
        
        # Total cost
        total_cost = holding_cost + ordering_cost + unreliability_penalty + \
                    (unit_price * annual_demand)
        
        results.append({
            'supplier': supplier['name'],
            'lead_time': lead_time,
            'unit_price': unit_price,
            'eoq': eoq,
            'rop': rop,
            'total_annual_cost': round(total_cost, 2),
            'reliability': reliability,
            'recommendation': 'Optimal' if len(results) == 0 else ''
        })
    
    # Find cheapest option
    results_sorted = sorted(results, key=lambda x: x['total_annual_cost'])
    results_sorted[0]['recommendation'] = 'Optimal'
    
    return results_sorted

# ========== NOVELTY 6: SEASONAL DEMAND ADJUSTMENT ==========
def calculate_seasonal_adjusted_rop(base_rop, season_factor, forecast_accuracy=0.85):
    """
    NOVELTY: Seasonal ROP Adjustment
    
    Adjusts ROP based on:
    - Seasonal demand patterns (higher in peak seasons)
    - Forecast accuracy (lower accuracy = higher safety buffer)
    
    Parameters:
    - base_rop: ROP for normal season
    - season_factor: Demand multiplier (1.5 = 50% higher, 0.8 = 20% lower)
    - forecast_accuracy: 0-1 (lower = more conservative)
    """
    
    seasonal_rop = base_rop * season_factor
    
    # Increase safety stock if forecast accuracy is low
    safety_adjustment = (1 - forecast_accuracy) * 0.5
    adjusted_rop = seasonal_rop * (1 + safety_adjustment)
    
    return round(adjusted_rop, 2)

# ========== NOVELTY 7: MULTI-OBJECTIVE OPTIMIZATION ==========
def optimize_inventory_policy(daily_demand, lead_time, holding_cost_per_unit,
                             order_cost, stockout_cost, service_level=0.95):
    """
    NOVELTY: Pareto-Optimal Inventory Policy
    
    Optimizes multiple conflicting objectives:
    1. Minimize total cost
    2. Maximize service level
    3. Minimize average inventory
    
    Returns: Optimal ROP and ROQ that balance these trade-offs
    """
    
    def total_cost(params):
        """Objective function: Total inventory cost"""
        rop, roq = params
        
        # Annual holding cost
        avg_inventory = roq / 2 + rop
        holding = avg_inventory * holding_cost_per_unit * 365
        
        # Annual ordering cost
        num_orders = (daily_demand * 365) / max(roq, 1)
        ordering = num_orders * order_cost
        
        # Expected stockout cost
        # Simplified: depends on demand distribution
        demand_std = daily_demand * 0.2
        z = 1.645  # 95% service level
        safety_stock = z * demand_std * np.sqrt(lead_time)
        stockout_risk = max(0, rop - safety_stock) / (daily_demand * lead_time + 1)
        stockout = stockout_risk * stockout_cost * 365
        
        return holding + ordering + stockout
    
    # Initial guess
    eoq = calculate_eoq(daily_demand * 365, order_cost, holding_cost_per_unit)
    base_rop = calculate_rop(daily_demand, lead_time)
    x0 = [base_rop, max(eoq, 1)]
    
    # Optimize
    bounds = [(0, base_rop * 3), (1, base_rop * 3)]
    result = minimize(total_cost, x0, method='L-BFGS-B', bounds=bounds)
    
    optimal_rop, optimal_roq = result.x
    min_cost = result.fun
    
    return {
        'optimal_rop': round(optimal_rop, 2),
        'optimal_roq': round(optimal_roq, 2),
        'minimum_cost': round(min_cost, 2),
        'eoq': round(eoq, 2),
        'service_level': service_level,
        'annual_orders': round((daily_demand * 365) / optimal_roq, 1)
    }

# ========== NOVELTY 8: INVENTORY TURNOVER OPTIMIZATION ==========
def calculate_turnover_rate(annual_sales, average_inventory):
    """
    Calculate inventory turnover rate
    Higher = More efficient inventory management
    """
    if average_inventory <= 0:
        return 0
    
    return round(annual_sales / average_inventory, 2)

def recommend_turnover_target(category, current_turnover):
    """
    Recommend ideal turnover rate by category
    """
    category_benchmarks = {
        'Electronics': {'min': 4, 'target': 8, 'max': 12},
        'Groceries': {'min': 12, 'target': 20, 'max': 30},
        'Toys': {'min': 2, 'target': 4, 'max': 6},
        'Clothing': {'min': 3, 'target': 6, 'max': 10},
        'Home': {'min': 2, 'target': 4, 'max': 8}
    }
    
    benchmark = category_benchmarks.get(category, {'min': 4, 'target': 8, 'max': 12})
    
    if current_turnover < benchmark['min']:
        recommendation = f"⚠️ Low Turnover: Consider markdown strategy or bundling"
        priority = "High"
    elif current_turnover < benchmark['target']:
        recommendation = f"→ Below Target: Room for improvement"
        priority = "Medium"
    elif current_turnover <= benchmark['max']:
        recommendation = f"✅ Optimal Turnover: Current strategy working well"
        priority = "Low"
    else:
        recommendation = f"⬆️ High Turnover: May indicate frequent stockouts"
        priority = "Medium"
    
    return {
        'current': current_turnover,
        'target': benchmark['target'],
        'benchmark': benchmark,
        'recommendation': recommendation,
        'priority': priority
    }

# ========== NOVELTY 9: INVENTORY HEALTH SCORE ==========
def calculate_inventory_health_score(products_metrics):
    """
    NOVELTY: Comprehensive Inventory Health Scoring
    
    Evaluates:
    - Stock turnover efficiency
    - Stockout risk
    - Overstock risk
    - Days of supply
    
    Returns: 0-100 score (higher = healthier)
    """
    
    scores = {}
    
    for product_id, metrics in products_metrics.items():
        # Turnover efficiency score (higher is better, capped at 40 points)
        turnover = metrics.get('turnover_rate', 0)
        turnover_target = metrics.get('turnover_target', 8)
        turnover_score = min(40 * (turnover / turnover_target), 40)
        
        # Stockout risk score (lower days left = higher risk)
        days_left = metrics.get('days_left', 30)
        if days_left > 30:
            stockout_score = 30
        elif days_left > 15:
            stockout_score = 20
        elif days_left > 7:
            stockout_score = 10
        else:
            stockout_score = 0
        
        # Overstock risk score (higher inventory = higher carrying cost)
        inventory_ratio = metrics.get('inventory_to_demand', 1)
        if inventory_ratio < 2:
            overstock_score = 20
        elif inventory_ratio < 4:
            overstock_score = 15
        else:
            overstock_score = 5
        
        # Safety stock adequacy
        safety_score = metrics.get('safety_score', 10)
        
        # Total health score
        total_score = turnover_score + stockout_score + overstock_score + safety_score
        
        scores[product_id] = {
            'health_score': round(min(total_score, 100), 1),
            'turnover_component': round(turnover_score, 1),
            'stockout_component': round(stockout_score, 1),
            'overstock_component': round(overstock_score, 1),
            'status': 'Healthy' if total_score > 70 else ('At Risk' if total_score > 40 else 'Critical')
        }
    
    return scores

# ========== MAIN DECISION ENGINE ==========
def generate_recommendation(product_id, daily_demand, inventory_level, 
                           lead_time, category, forecast_confidence):
    """
    COMPREHENSIVE: Generate actionable inventory decision
    """
    
    # Calculate key metrics
    rop = calculate_rop(daily_demand, lead_time)
    eoq = calculate_eoq(daily_demand * 365, order_cost=50, holding_cost=5)
    days_left = inventory_level / (daily_demand + 0.1)
    
    # Determine action
    if inventory_level < rop:
        action = "🔴 ORDER NOW - Stock below ROP"
        urgency = "CRITICAL"
        quantity = max(eoq, rop - inventory_level)
    elif days_left < 7:
        action = "🟡 ORDER SOON - Stock depleting rapidly"
        urgency = "HIGH"
        quantity = eoq
    elif inventory_level > rop * 2:
        action = "🟢 Consider Promotion - High stock level"
        urgency = "LOW"
        quantity = 0
    else:
        action = "✅ Stock Balanced - No action needed"
        urgency = "NONE"
        quantity = 0
    
    return {
        'product_id': product_id,
        'action': action,
        'urgency': urgency,
        'recommended_quantity': round(quantity, 0),
        'reorder_point': round(rop, 2),
        'economic_order_quantity': round(eoq, 2),
        'days_of_stock': round(days_left, 1),
        'confidence': round(forecast_confidence, 1)
    }
