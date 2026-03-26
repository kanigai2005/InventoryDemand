#!/usr/bin/env python3
"""
AI Inventory Pro - FastAPI Backend
Exposes all ML engine logic as REST API endpoints for the Next.js frontend.
"""

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from pydantic import BaseModel
from typing import Optional, List
import pandas as pd
import numpy as np
import datetime
import os
import re
import secrets

# Internal modules
import db_manager as db
import features
import model
import decision_engine

# ── App Init ───────────────────────────────────────────────────────────────────
app = FastAPI(
    title="AI Inventory Pro API",
    description="Climate-Adaptive AI Inventory Management System for Indian Retail",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

db.init_db()
db.init_product_db()

security = HTTPBasic()

CSV_PATH = os.path.join(os.path.dirname(__file__), "..", "retail_store_inventory.csv")

# ── In-memory model cache ───────────────────────────────────────────────────────
_model_cache: dict = {}


def _load_dataset():
    df = pd.read_csv(CSV_PATH, low_memory=False)
    db.seed_registry_from_csv(df)
    result = features.prepare_dataset(CSV_PATH)
    return df, result


def get_cached_model(p_id, X_tr, y_tr, X_te, y_te):
    cache = _model_cache.get(p_id)
    if cache and cache["counter"] < 50:
        cache["counter"] += 1
        return cache["model"], cache["best_name"]

    results = {}
    for m_type in ["ols", "ridge", "lasso"]:
        m = model.LinearRegressionModels(mode=m_type)
        m.fit(X_tr, y_tr)
        results[m_type] = np.mean(np.abs(y_te - m.predict(X_te)))

    best_mode = min(results, key=results.get)
    best_m = model.LinearRegressionModels(mode=best_mode)
    best_m.fit(X_tr, y_tr)
    _model_cache[p_id] = {"model": best_m, "counter": 0, "best_name": best_mode}
    return best_m, best_mode


# ── Auth ───────────────────────────────────────────────────────────────────────
class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    success: bool
    role: Optional[str] = None
    username: Optional[str] = None
    message: str


@app.post("/api/auth/login", response_model=LoginResponse)
def login(req: LoginRequest):
    role = db.check_user(req.username, req.password)
    if role:
        return LoginResponse(success=True, role=role, username=req.username, message="Login successful")
    raise HTTPException(status_code=401, detail="Invalid credentials")


# ── Dashboard ─────────────────────────────────────────────────────────────────
@app.get("/api/dashboard/summary")
def get_dashboard_summary():
    df, (X_tr, X_te, y_r_tr, y_r_te, _, _, X_mean, X_std, _, _, _) = _load_dataset()
    current_season = features.get_indian_season()
    season_names = {0: "Summer", 1: "Monsoon", 2: "Post-Monsoon", 3: "Winter"}
    season_emojis = {0: "☀️", 1: "🌧️", 2: "🍂", 3: "❄️"}
    is_weekend = 1 if datetime.datetime.now().weekday() >= 5 else 0

    slow_movers, hero_products = [], []

    for p_id in df["Product ID"].unique():
        prod_data = df[df["Product ID"] == p_id]
        if len(prod_data) == 0:
            continue
        prod_row = prod_data.iloc[-1]
        p_model, _ = get_cached_model(p_id, X_tr, y_r_tr, X_te, y_r_te)
        # Use the same feature columns as training
        input_vec = np.array([
            prod_row["Inventory Level"],
            prod_row.get("lag_1", 0),
            current_season,
            is_weekend,
            prod_row.get("rolling_mean_7", 0),
            prod_row.get("is_holiday", 0),
            prod_row.get("season_multiplier", 1.0),
            prod_row.get("days_to_holiday", 30)
        ])
        scaled_input = (input_vec - X_mean) / (X_std + 1e-8)
        daily_demand = max(0.1, p_model.predict(scaled_input.reshape(1, -1))[0])
        days_left = prod_row["Inventory Level"] / daily_demand

        if days_left < 7:
            hero_products.append(p_id)
        elif days_left > 30:
            slow_movers.append(p_id)

    analytics = db.get_system_analytics()

    return {
        "total_products": int(df["Product ID"].nunique()),
        "total_records": int(len(df)),
        "slow_movers": len(slow_movers),
        "hero_products": len(hero_products),
        "current_season": season_names[current_season],
        "season_emoji": season_emojis[current_season],
        "total_users": analytics.get("total_users", 0),
        "today_actions": analytics.get("today_actions", 0),
        "categories": list(df["Category"].unique()),
        "regions": list(df["Region"].unique()),
    }


@app.get("/api/dashboard/category-health")
def get_category_health():
    df, _ = _load_dataset()
    result = []
    for category in df["Category"].unique():
        cat_data = df[df["Category"] == category]
        avg_inventory = cat_data["Inventory Level"].mean()
        avg_sold = cat_data["Units Sold"].mean()
        turnover_ratio = avg_sold / (avg_inventory + 1)
        health_score = min(100, turnover_ratio * 100)
        result.append({
            "category": category,
            "avg_stock": round(float(avg_inventory), 1),
            "avg_daily_sales": round(float(avg_sold), 1),
            "turnover_ratio": round(float(turnover_ratio), 3),
            "health_score": round(float(health_score), 1),
        })
    return {"data": sorted(result, key=lambda x: x["health_score"], reverse=True)}


@app.get("/api/dashboard/regional-performance")
def get_regional_performance():
    df, _ = _load_dataset()
    result = []
    for region in df["Region"].unique():
        r_data = df[df["Region"] == region]
        result.append({
            "region": region,
            "avg_stock_level": round(float(r_data["Inventory Level"].mean()), 1),
            "total_units_sold": int(r_data["Units Sold"].sum()),
            "products": int(r_data["Product ID"].nunique()),
        })
    return {"data": result}


# ── Smart Alerts ──────────────────────────────────────────────────────────────
@app.get("/api/alerts")
def get_stockout_alerts():
    df, (X_tr, X_te, y_r_tr, y_r_te, _, _, X_mean, X_std, _, _, _) = _load_dataset()
    current_season = features.get_indian_season()
    is_weekend = 1 if datetime.datetime.now().weekday() >= 5 else 0

    alerts = []
    for p_id in df["Product ID"].unique():
        prod_data = df[df["Product ID"] == p_id]
        if len(prod_data) == 0:
            continue
        prod_row = prod_data.iloc[-1]
        p_model, m_name = get_cached_model(p_id, X_tr, y_r_tr, X_te, y_r_te)

        # Use the same feature columns as training
        input_vec = np.array([
            prod_row["Inventory Level"],
            prod_row.get("lag_1", 0),
            current_season,
            is_weekend,
            prod_row.get("rolling_mean_7", 0),
            prod_row.get("is_holiday", 0),
            prod_row.get("season_multiplier", 1.0),
            prod_row.get("days_to_holiday", 30)
        ])
        scaled_input = (input_vec - X_mean) / (X_std + 1e-8)
        daily_demand = max(0.1, p_model.predict(scaled_input.reshape(1, -1))[0])
        days_left = prod_row["Inventory Level"] / daily_demand if daily_demand > 0 else 999
        confidence = p_model.get_confidence_score(X_te, y_r_te)

        if days_left < 15:
            risk_level = "CRITICAL" if days_left < 5 else ("HIGH" if days_left < 10 else "MEDIUM")
            alerts.append({
                "product_id": p_id,
                "product": db.get_product_name(p_id),
                "stock": int(prod_row["Inventory Level"]),
                "days_left": round(float(days_left), 1),
                "daily_demand": round(float(daily_demand), 2),
                "risk_level": risk_level,
                "confidence": round(float(confidence), 1),
                "category": str(prod_row["Category"]),
                "region": str(prod_row["Region"]),
            })

    alerts.sort(key=lambda x: x["days_left"])
    critical = sum(1 for a in alerts if a["risk_level"] == "CRITICAL")
    high = sum(1 for a in alerts if a["risk_level"] == "HIGH")
    medium = sum(1 for a in alerts if a["risk_level"] == "MEDIUM")

    return {"alerts": alerts, "summary": {"critical": critical, "high": high, "medium": medium, "total": len(alerts)}}


# ── Bundle Optimizer ──────────────────────────────────────────────────────────
@app.get("/api/bundles")
def get_bundle_suggestions():
    df, (X_tr, X_te, y_r_tr, y_r_te, _, _, X_mean, X_std, _, _, _) = _load_dataset()
    current_season = features.get_indian_season()
    season_names = {0: "☀️ Summer", 1: "🌧️ Monsoon", 2: "🍂 Post-Monsoon", 3: "❄️ Winter"}
    is_weekend = 1 if datetime.datetime.now().weekday() >= 5 else 0

    slow_movers, hero_products, product_metrics = [], [], {}

    for p_id in df["Product ID"].unique():
        prod_data = df[df["Product ID"] == p_id]
        if len(prod_data) == 0:
            continue
        prod_row = prod_data.iloc[-1]
        p_model, _ = get_cached_model(p_id, X_tr, y_r_tr, X_te, y_r_te)

        # Use the same feature columns as training
        input_vec = np.array([
            prod_row["Inventory Level"],
            prod_row.get("lag_1", 0),
            current_season,
            is_weekend,
            prod_row.get("rolling_mean_7", 0),
            prod_row.get("is_holiday", 0),
            prod_row.get("season_multiplier", 1.0),
            prod_row.get("days_to_holiday", 30)
        ])
        scaled_input = (input_vec - X_mean) / (X_std + 1e-8)
        daily_demand = max(0.1, p_model.predict(scaled_input.reshape(1, -1))[0])
        days_left = prod_row["Inventory Level"] / daily_demand

        product_metrics[p_id] = {
            "name": db.get_product_name(p_id),
            "days_left": float(days_left),
            "daily_demand": float(daily_demand),
            "inventory": int(prod_row["Inventory Level"]),
            "category": str(prod_row["Category"]),
            "price": float(prod_row.get("Price", 100)),
            "competitor_price": float(prod_row.get("Competitor Pricing", prod_row.get("Price", 100))),
            "confidence": float(p_model.get_confidence_score(X_te, y_r_te)),
        }

        if days_left < 7:
            hero_products.append(p_id)
        elif days_left > 30:
            slow_movers.append(p_id)

    bundles = []
    for i in range(min(len(slow_movers), 8)):
        dead_id = slow_movers[i]
        hero_id = hero_products[i % len(hero_products)] if hero_products else slow_movers[(i + 1) % len(slow_movers)]
        if dead_id == hero_id:
            continue

        dead_m = product_metrics[dead_id]
        hero_m = product_metrics[hero_id]

        days_factor = min(dead_m["days_left"] / 150, 0.4)
        demand_diff = abs(dead_m["daily_demand"] - hero_m["daily_demand"]) / max(hero_m["daily_demand"], 0.1)
        demand_bonus = min(demand_diff * 0.1, 0.1)
        dynamic_discount = round((days_factor + demand_bonus) * 100, 1)

        original_price = dead_m["price"] + hero_m["price"]
        discount_amount = (original_price * dynamic_discount) / 100
        final_price = original_price - discount_amount
        combined_confidence = (dead_m["confidence"] + hero_m["confidence"]) / 2

        bundles.append({
            "dead_id": dead_id,
            "hero_id": hero_id,
            "dead_name": dead_m["name"],
            "hero_name": hero_m["name"],
            "dead_category": dead_m["category"],
            "hero_category": hero_m["category"],
            "days_left": round(dead_m["days_left"], 1),
            "discount": dynamic_discount,
            "original_price": round(original_price, 2),
            "bundle_price": round(final_price, 2),
            "savings": round(discount_amount, 2),
            "confidence": round(combined_confidence, 1),
            "season": season_names[current_season],
        })

    bundles.sort(key=lambda x: x["confidence"], reverse=True)
    return {
        "bundles": bundles,
        "slow_movers_count": len(slow_movers),
        "hero_products_count": len(hero_products),
        "current_season": season_names[current_season],
    }


# ── Dynamic Pricing ───────────────────────────────────────────────────────────
@app.get("/api/products")
def get_products():
    df, _ = _load_dataset()
    products = []
    for p_id in df["Product ID"].unique():
        products.append({"id": p_id, "name": db.get_product_name(p_id)})
    return {"products": products}


@app.get("/api/pricing/{product_id}")
def get_dynamic_price(product_id: str):
    df, (X_tr, X_te, y_r_tr, y_r_te, _, _, X_mean, X_std, _, _, _) = _load_dataset()

    prod_data_all = df[df["Product ID"] == product_id]
    if len(prod_data_all) == 0:
        raise HTTPException(status_code=404, detail="Product not found")

    prod_data = prod_data_all.iloc[-1]
    current_season = features.get_indian_season()
    is_weekend = 1 if datetime.datetime.now().weekday() >= 5 else 0

    p_model, best_name = get_cached_model(product_id, X_tr, y_r_tr, X_te, y_r_te)
    input_vec = np.array([
        prod_data["Inventory Level"],
        prod_data.get("lag_1", 0),
        current_season,
        is_weekend,
        prod_data.get("rolling_mean_7", 0),
        prod_data.get("is_holiday", 0),
        prod_data.get("season_multiplier", 1.0),
        prod_data.get("days_to_holiday", 30)
    ])
    scaled_input = (input_vec - X_mean) / (X_std + 1e-8)
    daily_demand = max(0.1, p_model.predict(scaled_input.reshape(1, -1))[0])
    days_left = prod_data["Inventory Level"] / daily_demand

    base_price = float(prod_data.get("Price", 100))
    competitor_price = float(prod_data.get("Competitor Pricing", base_price))

    # Dynamic price calculation
    if prod_data["Inventory Level"] > daily_demand * 60:
        inv_factor = 0.75
    elif prod_data["Inventory Level"] > daily_demand * 30:
        inv_factor = 0.85
    elif prod_data["Inventory Level"] > daily_demand * 15:
        inv_factor = 0.95
    else:
        inv_factor = 1.05

    demand_factor = 1.05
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

    price_ratio = competitor_price / base_price if base_price > 0 else 1.0
    competitor_factor = float(np.clip(price_ratio, 0.95, 1.05))
    season_multiplier = 1.2 if current_season == 1 and prod_data["Category"] == "Groceries" else 1.0

    final_price = round(base_price * inv_factor * demand_factor * time_factor * competitor_factor * season_multiplier, 2)
    price_change_pct = ((final_price - base_price) / base_price) * 100 if base_price > 0 else 0

    rop = decision_engine.calculate_rop(daily_demand, lead_time=3)
    eoq = decision_engine.calculate_eoq(daily_demand * 365)
    recommendation = decision_engine.generate_recommendation(
        product_id, daily_demand, prod_data["Inventory Level"], 3, prod_data["Category"],
        p_model.get_confidence_score(X_te, y_r_te)
    )

    return {
        "product_id": product_id,
        "product_name": db.get_product_name(product_id),
        "base_price": base_price,
        "competitor_price": competitor_price,
        "recommended_price": final_price,
        "price_change_pct": round(price_change_pct, 2),
        "daily_demand": round(float(daily_demand), 2),
        "days_left": round(float(days_left), 1),
        "stock": int(prod_data["Inventory Level"]),
        "model_used": best_name,
        "confidence": round(float(p_model.get_confidence_score(X_te, y_r_te)), 1),
        "rop": round(float(rop), 2),
        "eoq": round(float(eoq), 2),
        "recommendation": recommendation,
        "category": str(prod_data["Category"]),
        "region": str(prod_data["Region"]),
        "season": {0: "Summer", 1: "Monsoon", 2: "Post-Monsoon", 3: "Winter"}[current_season],
    }


# ── Inventory History ─────────────────────────────────────────────────────────
@app.get("/api/history")
def get_history(product_id: Optional[str] = None, category: Optional[str] = None, region: Optional[str] = None, limit: int = 200):
    df, _ = _load_dataset()
    filtered = df.copy()
    if product_id:
        filtered = filtered[filtered["Product ID"] == product_id]
    if category:
        filtered = filtered[filtered["Category"] == category]
    if region:
        filtered = filtered[filtered["Region"] == region]

    recent = filtered.tail(limit)
    records = recent.fillna("").to_dict(orient="records")
    return {"data": records, "total": len(filtered), "showing": len(recent)}


# ── Inventory Operations ───────────────────────────────────────────────────────
class InventoryUpdateRequest(BaseModel):
    product_id: str
    operation: str  # "add" or "sale"
    quantity: int
    username: str = "system"


@app.post("/api/inventory/update")
def update_inventory(req: InventoryUpdateRequest):
    df = pd.read_csv(CSV_PATH, low_memory=False)
    prod_data = df[df["Product ID"] == req.product_id]
    if len(prod_data) == 0:
        raise HTTPException(status_code=404, detail="Product not found")

    last = prod_data.iloc[-1].copy()
    last["Date"] = datetime.date.today().strftime("%d-%m-%Y")

    if req.operation == "add":
        last["Inventory Level"] += req.quantity
        last["Units Sold"] = 0
        action = "STOCK_ADD"
    elif req.operation == "sale":
        if last["Inventory Level"] < req.quantity:
            raise HTTPException(status_code=400, detail="Insufficient stock")
        last["Inventory Level"] -= req.quantity
        last["Units Sold"] = req.quantity
        action = "SALE"
    else:
        raise HTTPException(status_code=400, detail="Invalid operation")

    df = pd.concat([df, pd.DataFrame([last])], ignore_index=True)
    df.to_csv(CSV_PATH, index=False)
    db.log_action(req.username, action, req.product_id, f"Qty: {req.quantity}")

    return {"success": True, "message": f"Inventory updated. New level: {int(last['Inventory Level'])}"}


# ── Product Registration ──────────────────────────────────────────────────────
class RegisterProductRequest(BaseModel):
    name: str
    category: str
    region: str
    stock: int
    price: float
    username: str = "system"


@app.post("/api/products/register")
def register_product(req: RegisterProductRequest):
    df = pd.read_csv(CSV_PATH, low_memory=False)
    existing = df["Product ID"].unique()
    nums = [int(re.findall(r"\d+", pid)[0]) for pid in existing if re.findall(r"\d+", pid)]
    next_id = f"P{max(nums) + 1:03d}" if nums else "P001"

    db.register_product(next_id, req.name, req.category)

    new_row = {
        "Date": datetime.date.today().strftime("%d-%m-%Y"),
        "Store ID": df["Store ID"].iloc[0] if len(df) > 0 else "S001",
        "Product ID": next_id,
        "Category": req.category,
        "Region": req.region,
        "Inventory Level": req.stock,
        "Units Sold": 0,
        "Weather Condition": "Sunny",
        "Holiday/Promotion": "No",
        "Price": req.price,
    }

    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    df.to_csv(CSV_PATH, index=False)
    db.log_action(req.username, "PRODUCT_REGISTERED", next_id, f"{req.name} @ ₹{req.price}")

    return {"success": True, "product_id": next_id, "message": f"Product registered as {next_id}"}


# ── User Management ───────────────────────────────────────────────────────────
class CreateUserRequest(BaseModel):
    username: str
    password: str
    role: str


@app.get("/api/users")
def get_users():
    users = db.get_all_users()
    return {"users": [{"username": u[0], "role": u[1], "created_at": str(u[2]), "last_login": str(u[3])} for u in users]}


@app.post("/api/users")
def create_user(req: CreateUserRequest):
    success = db.add_user(req.username, req.password, req.role)
    if not success:
        raise HTTPException(status_code=400, detail="User already exists")
    return {"success": True, "message": f"User '{req.username}' created with role '{req.role}'"}


@app.delete("/api/users/{username}")
def delete_user(username: str):
    success = db.delete_user(username)
    if not success:
        raise HTTPException(status_code=400, detail="Failed to delete user")
    return {"success": True, "message": f"User '{username}' deleted"}


# ── Audit Log ─────────────────────────────────────────────────────────────────
@app.get("/api/audit-log")
def get_audit_log(limit: int = 100):
    logs = db.get_audit_log(limit)
    return {"logs": [{"username": l[0], "action": l[1], "resource": l[2], "details": l[3], "timestamp": str(l[4])} for l in logs]}


# ── Season Info ───────────────────────────────────────────────────────────────
@app.get("/api/season")
def get_season():
    season_code = features.get_indian_season()
    season_info = {
        0: {"name": "Summer", "emoji": "☀️", "months": "Mar–Jun", "tip": "Push cooling products & beverages"},
        1: {"name": "Monsoon", "emoji": "🌧️", "months": "Jul–Sep", "tip": "Umbrellas, raincoats, waterproof items in demand"},
        2: {"name": "Post-Monsoon", "emoji": "🍂", "months": "Oct–Nov", "tip": "Diwali season — electronics & gifts surge"},
        3: {"name": "Winter", "emoji": "❄️", "months": "Dec–Feb", "tip": "Winter clothing, heaters, blankets trending"},
    }
    info = season_info[season_code]
    multiplier_info = features.is_festival_season(datetime.date.today())
    return {
        "code": season_code,
        "name": info["name"],
        "emoji": info["emoji"],
        "months": info["months"],
        "tip": info["tip"],
        "demand_multiplier": multiplier_info[0],
        "festival": multiplier_info[1],
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
