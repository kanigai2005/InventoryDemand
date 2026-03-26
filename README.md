# AI Inventory Pro — Full-Stack Edition (India)
AI-powered Climate-Adaptive Inventory Management System for Indian Retail.

This version is a full-stack renovation of the original AI Inventory Pro system, separated into a **FastAPI backend** (ML engine) and a **Next.js frontend** (Premium Dashboard).

## 🌟 Tech Stack
- **Backend**: FastAPI, Python 3.12+, Uvicorn, Pandas, Scipy (ML Models)
- **Frontend**: Next.js 14, TypeScript, TailwindCSS, Glassmorphism Design
- **Database**: SQLite (Audit records, user management, and product registry)

## 📁 Architecture
- `/backend`: Core Python ML engine + REST API endpoints.
- `/frontend`: Modern dashboard for management and real-time visualization.
- `/legacy_backup`: Original single-file Streamlit implementation.

## ✨ 10 Major Innovations Included
1. **Climate-Adaptive Bundle Optimizer** (Recovers Dead Capital)
2. **Predictive Stockout Alerts** (AI Confidence Scoring)
3. **Dynamic Pricing Engine** (Seasonality + Competitive Data)
4. **Inventory Health Dashboard** (Efficiency Scoring)
5. **Smart Reorder Recommendations** (Lead Time Optimized)
6. **ML Tournament System** (Auto-selects OLS, Ridge, or Lasso per product)
7. **Economic Order Quantity (EOQ)** (Balances holding & ordering costs)
8. **Indian Seasonal Support** (Summer, Monsoon, Post-Monsoon, Winter)
9. **Full Audit Logging** (Traceability for every stock change)
10. **Role-Based Access Control** (Admin and Staff views)

## 🚀 Getting Started

### 1. Start the Backend
```bash
cd backend
python -m uvicorn main_api:app --host 0.0.0.0 --port 8000 --reload
```

### 2. Start the Frontend
```bash
cd frontend
npm run dev
```

Visit [http://localhost:3000](http://localhost:3000)

## 👤 Credentials (Demo)
- **Username**: `admin`
- **Password**: `admin123`
- **Role**: Admin

---
*Created with ❤️ for Indian Retail Modernization*
