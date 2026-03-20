import pandas as pd
import numpy as np

def prepare_dataset(file_path):
    df = pd.read_csv(file_path)
    
    # 1. Cleaning & Sampling (Speed up the app)
    df['Date'] = pd.to_datetime(df['Date'])
    df = df.sort_values('Date').fillna(0)
    
    # Take a sample if dataset is too large for 'from-scratch' models
    if len(df) > 5000:
        df = df.sample(n=5000, random_state=42).sort_values('Date')

    # 2. Continuous Features
    df['lag_1'] = df.groupby('Product ID')['Units Sold'].shift(1).fillna(0)
    X = df[['Inventory Level', 'lag_1']].values
    y_reg = df['Units Sold'].values
    y_class = (y_reg > np.median(y_reg)).astype(int)
    
    # 3. Z-Score Scaling
    X_mean, X_std = np.mean(X, axis=0), np.std(X, axis=0)
    X_scaled = (X - X_mean) / (X_std + 1e-8)
    
    # 4. Concepts for Exp 2
    concepts = []
    for row in X[:50]:
        concepts.append(['High' if val > 50 else 'Low' for val in row])
    target_concepts = y_class[:50]
    
    split = int(len(X_scaled) * 0.8)
    return (X_scaled[:split], X_scaled[split:], 
            y_reg[:split], y_reg[split:], 
            y_class[:split], y_class[split:], 
            concepts, target_concepts)