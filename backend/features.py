#!/usr/bin/env python3
"""
Feature Engineering & Data Preparation Module
Includes:
- Indian climate/season detection
- Holiday/festival-based features
- Temporal pattern extraction
- Feature scaling and normalization
- Time series features (lag, rolling statistics)
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# ========== INDIAN SEASON DETECTION ==========
def get_indian_season():
    """
    Detect current Indian season based on meteorological classification
    
    Season Codes:
    0 = Summer (Mar-Jun): Hot, dry
    1 = Monsoon (Jul-Sep): Wet, rainy
    2 = Post-Monsoon (Oct-Nov): Cool, clearing
    3 = Winter (Dec-Feb): Cool, dry
    """
    month = datetime.now().month
    
    if month in [3, 4, 5, 6]:
        return 0  # Summer
    elif month in [7, 8, 9]:
        return 1  # Monsoon
    elif month in [10, 11]:
        return 2  # Post-Monsoon
    else:
        return 3  # Winter

def get_season_name(season_code):
    """Return human-readable season name"""
    seasons = {0: "Summer", 1: "Monsoon", 2: "Post-Monsoon", 3: "Winter"}
    return seasons.get(season_code, "Unknown")

# ========== INDIAN HOLIDAYS & FESTIVALS ==========
def get_indian_holidays(year=None):
    """
    Return major Indian holidays and festivals
    Impacts: Demand patterns, purchasing behavior
    """
    if year is None:
        year = datetime.now().year
    
    holidays = {
        'Republic Day': (1, 26),           # Jan 26
        'Holi': (3, 25),                   # Mar (approximate, lunar)
        'Easter': (4, 9),                  # Apr (varies)
        'Ramzan/Eid': (4, 11),             # Apr (lunar)
        'Labour Day': (5, 1),              # May 1
        'Buddha Purnima': (5, 23),         # May (lunar)
        'Independence Day': (8, 15),       # Aug 15
        'Janmashtami': (9, 7),             # Sep (lunar)
        'Ganesh Chaturthi': (9, 7),        # Sep (lunar)
        'Dussehra': (10, 2),               # Oct (lunar)
        'Diwali': (11, 1),                 # Nov (lunar)
        'Guru Nanak Jayanti': (11, 15),    # Nov
        'Christmas': (12, 25),             # Dec 25
    }
    
    return holidays

def is_holiday(date, year=None):
    """Check if a given date is a holiday"""
    if year is None:
        year = date.year
    
    holidays = get_indian_holidays(year)
    month = date.month
    day = date.day
    
    for holiday_name, (h_month, h_day) in holidays.items():
        # Approximate match (within 2 days for lunar holidays)
        if month == h_month and abs(day - h_day) <= 2:
            return True, holiday_name
    
    return False, None

def is_festival_season(date):
    """
    Detect peak festival/shopping seasons
    Returns multiplier for demand forecast
    """
    month = date.month
    
    # Diwali season (Oct-Nov): Major shopping season
    if month in [10, 11]:
        return 1.5, "Diwali Season"
    
    # Summer sales (May-Jun)
    elif month in [5, 6]:
        return 1.3, "Summer Sales"
    
    # Year-end sales (Dec)
    elif month == 12:
        return 1.4, "Year-End Sales"
    
    # Post-monsoon (Sep-Oct): Back-to-school
    elif month == 9:
        return 1.2, "Back-to-School"
    
    else:
        return 1.0, "Regular Period"

# ========== ADVANCED FEATURE ENGINEERING ==========
def prepare_dataset(data_input):
    """
    Comprehensive data preparation pipeline
    
    Returns tuple of 11 items (as expected by main.py):
    (X_train, X_test, y_reg_train, y_reg_test,
     y_class_train, y_class_test, X_mean, X_std,
     feature_cols, concepts, target_concepts)
    """
    
    # 1. Load & Clean Data
    if isinstance(data_input, str):
        df = pd.read_csv(data_input, low_memory=False)
    else:
        df = data_input.copy()
    
    # Parse dates with day-first format (Indian date format)
    df['Date'] = pd.to_datetime(df['Date'], dayfirst=True, errors='coerce')
    df = df.dropna(subset=['Date']).sort_values('Date')
    
    # Handle missing numeric values
    numeric_cols = df.select_dtypes(include='number').columns
    df[numeric_cols] = df[numeric_cols].fillna(0)
    
    # Ensure physical constraints: Stock cannot be negative
    if 'Inventory Level' in df.columns:
        df['Inventory Level'] = df['Inventory Level'].clip(lower=0)
    
    # 2. TEMPORAL FEATURES
    df['Year'] = df['Date'].dt.year
    df['Month'] = df['Date'].dt.month
    df['Day'] = df['Date'].dt.day
    df['DayOfWeek'] = df['Date'].dt.dayofweek  # 0=Monday, 6=Sunday
    df['is_weekend'] = df['DayOfWeek'].apply(lambda x: 1 if x >= 5 else 0)
    df['week_of_year'] = df['Date'].dt.isocalendar().week
    
    # 3. SEASONAL FEATURES
    df['season_code'] = df['Date'].dt.month.apply(
        lambda m: 0 if m in [3,4,5,6] else (1 if m in [7,8,9] else (2 if m in [10,11] else 3))
    )
    
    # Season-specific demand multiplier
    df['season_multiplier'] = df['Date'].apply(lambda d: is_festival_season(d)[0])
    
    # 4. HOLIDAY FEATURES
    df['is_holiday'] = df['Date'].apply(lambda d: 1 if is_holiday(d)[0] else 0)
    df['days_to_holiday'] = df['Date'].apply(
        lambda d: min([abs((datetime(d.year, m, day) - d).days) 
                      for m, day in get_indian_holidays(d.year).values()])
    )
    
    # 5. LAG FEATURES (Time series memory)
    df = df.sort_values(['Product ID', 'Date'])
    df['lag_1'] = df.groupby('Product ID')['Units Sold'].shift(1).fillna(0)
    df['lag_7'] = df.groupby('Product ID')['Units Sold'].shift(7).fillna(0)
    
    # Rolling statistics
    df['rolling_mean_7'] = df.groupby('Product ID')['Units Sold'].transform(
        lambda x: x.rolling(window=7, min_periods=1).mean()
    )
    df['rolling_std_7'] = df.groupby('Product ID')['Units Sold'].transform(
        lambda x: x.rolling(window=7, min_periods=1).std()
    ).fillna(0)
    
    # 6. INVENTORY RATIO FEATURES
    df['inventory_to_sales_ratio'] = (df['Inventory Level'] / (df['Units Sold'] + 1)).fillna(0)
    df['days_of_stock'] = df['Inventory Level'] / (df['lag_1'] + 0.1)
    
    # 7. FEATURE SELECTION (Core 8 features)
    feature_cols = [
        'Inventory Level',
        'lag_1',
        'season_code',
        'is_weekend',
        'rolling_mean_7',
        'is_holiday',
        'season_multiplier',
        'days_to_holiday'
    ]
    
    X = df[feature_cols].values
    y_reg = df['Units Sold'].values
    
    # 8. TARGET ENGINEERING
    # Regression target: Units Sold
    # Classification target: High demand vs Low demand
    y_class = (y_reg > np.percentile(y_reg[y_reg > 0], 50)).astype(int)
    
    # 9. SCALING (Standardization)
    X_mean = np.mean(X, axis=0)
    X_std = np.std(X, axis=0)
    X_scaled = (X - X_mean) / (X_std + 1e-8)
    
    # 10. CONCEPT DATA (For Candidate Elimination)
    # Discretized features for rule learning
    concepts = []
    for row in X[:20]:
        concept = []
        for i, val in enumerate(row):
            if i == 0:  # Inventory Level
                concept.append('High' if val > 100 else 'Low')
            elif i == 1:  # Lag_1
                concept.append('High' if val > 50 else 'Low')
            elif i == 2:  # Season Code
                concept.append(f'S{int(val)}')
            elif i == 3:  # Weekend
                concept.append('Weekend' if val > 0 else 'Weekday')
            else:
                concept.append('Normal' if val > 0 else 'Low')
        concepts.append(concept)
    
    target_concepts = y_class[:20]
    
    # 11. TRAIN-TEST SPLIT (80-20)
    split = int(len(X_scaled) * 0.8)
    
    X_train = X_scaled[:split]
    X_test = X_scaled[split:]
    y_reg_train = y_reg[:split]
    y_reg_test = y_reg[split:]
    y_class_train = y_class[:split]
    y_class_test = y_class[split:]
    
    # Ensure we return exactly 11 items
    return (
        X_train, X_test,
        y_reg_train, y_reg_test,
        y_class_train, y_class_test,
        X_mean, X_std,
        feature_cols,
        concepts, target_concepts
    )

# ========== NOVELTY: DEMAND PATTERN ANALYSIS ==========
def analyze_demand_patterns(df):
    """
    Identify and characterize demand patterns by product/category
    Returns: Pattern signatures for clustering similar products
    """
    patterns = {}
    
    for product_id in df['Product ID'].unique():
        prod_data = df[df['Product ID'] == product_id].sort_values('Date')
        
        if len(prod_data) < 7:
            continue
        
        sales = prod_data['Units Sold'].values
        
        # Pattern metrics
        avg_sales = np.mean(sales)
        volatility = np.std(sales) / (avg_sales + 1)
        trend = np.polyfit(range(len(sales)), sales, 1)[0]
        
        # Seasonality score (correlation with time-of-year)
        # Simplified: compare peak months
        by_month = prod_data.groupby(prod_data['Date'].dt.month)['Units Sold'].mean()
        seasonality = np.std(by_month) / (np.mean(by_month) + 1)
        
        patterns[product_id] = {
            'avg_sales': avg_sales,
            'volatility': volatility,
            'trend': trend,
            'seasonality': seasonality,
            'pattern_type': classify_pattern(volatility, trend, seasonality)
        }
    
    return patterns

def classify_pattern(volatility, trend, seasonality):
    """Classify demand pattern"""
    if volatility > 0.5:
        return "Volatile"
    elif trend > 0:
        return "Growing"
    elif trend < 0:
        return "Declining"
    elif seasonality > 0.3:
        return "Seasonal"
    else:
        return "Stable"

# ========== NOVELTY: ANOMALY DETECTION ==========
def detect_inventory_anomalies(df, threshold=2.5):
    """
    Detect unusual inventory patterns using statistical methods
    Returns: List of anomalies with explanation
    """
    anomalies = []
    
    for product_id in df['Product ID'].unique():
        prod_data = df[df['Product ID'] == product_id].sort_values('Date')
        
        if len(prod_data) < 10:
            continue
        
        inventory = prod_data['Inventory Level'].values
        sales = prod_data['Units Sold'].values
        
        # Z-score based detection
        z_scores_inv = np.abs((inventory - np.mean(inventory)) / (np.std(inventory) + 1e-8))
        z_scores_sal = np.abs((sales - np.mean(sales)) / (np.std(sales) + 1e-8))
        
        for i, (z_inv, z_sal) in enumerate(zip(z_scores_inv, z_scores_sal)):
            if z_inv > threshold or z_sal > threshold:
                anomalies.append({
                    'product_id': product_id,
                    'date': prod_data.iloc[i]['Date'],
                    'inventory': inventory[i],
                    'sales': sales[i],
                    'type': 'Inventory Spike' if z_inv > threshold else 'Sales Spike',
                    'severity': 'High' if max(z_inv, z_sal) > threshold * 1.5 else 'Medium'
                })
    
    return anomalies

# ========== NOVELTY: FORECAST CONFIDENCE ESTIMATION ==========
def estimate_forecast_confidence(historical_data, horizon=7):
    """
    Estimate confidence in demand forecasts
    Based on: Data length, volatility, seasonality stability
    """
    
    if len(historical_data) < 7:
        return 0.3, "Insufficient Data"
    
    volatility = np.std(historical_data) / (np.mean(historical_data) + 1)
    
    if volatility > 1.0:
        confidence = 0.4
        reason = "High Volatility"
    elif volatility > 0.5:
        confidence = 0.65
        reason = "Moderate Volatility"
    else:
        confidence = 0.85
        reason = "Stable Pattern"
    
    # Adjust for data age (more recent data = higher confidence)
    age_factor = min(len(historical_data) / 90, 1.0)  # 90 days = max confidence
    final_confidence = confidence * age_factor
    
    return min(final_confidence * 100, 100), reason

# ========== DATA QUALITY METRICS ==========
def assess_data_quality(df):
    """
    Evaluate data quality and completeness
    Returns: Quality score 0-100
    """
    
    metrics = {
        'completeness': 100 * (1 - df.isnull().sum().sum() / (len(df) * len(df.columns))),
        'temporal_coverage': 100 * len(df.groupby('Date')) / 365,  # Days covered
        'products_coverage': len(df['Product ID'].unique()) / 100 * 100,  # Assuming ~100 products
    }
    
    overall_quality = np.mean(list(metrics.values()))
    
    return {
        'overall_score': overall_quality,
        'metrics': metrics,
        'quality_level': 'High' if overall_quality > 80 else ('Medium' if overall_quality > 60 else 'Low')
    }
