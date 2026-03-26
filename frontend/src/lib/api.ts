// src/lib/api.ts
// Centralised API client for the FastAPI backend

const BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

async function apiFetch<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(options?.headers ?? {}) },
    ...options,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail ?? 'API error');
  }
  return res.json();
}

// ── Auth ──────────────────────────────────────────────────────────────────────
export const login = (username: string, password: string) =>
  apiFetch<{ success: boolean; role: string; username: string; message: string }>(
    '/api/auth/login', { method: 'POST', body: JSON.stringify({ username, password }) }
  );

// ── Dashboard ─────────────────────────────────────────────────────────────────
export const getDashboardSummary = () =>
  apiFetch<{
    total_products: number; total_records: number; slow_movers: number;
    hero_products: number; current_season: string; season_emoji: string;
    total_users: number; today_actions: number; categories: string[]; regions: string[];
  }>('/api/dashboard/summary');

export const getCategoryHealth = () =>
  apiFetch<{ data: { category: string; avg_stock: number; avg_daily_sales: number; turnover_ratio: number; health_score: number }[] }>(
    '/api/dashboard/category-health'
  );

export const getRegionalPerformance = () =>
  apiFetch<{ data: { region: string; avg_stock_level: number; total_units_sold: number; products: number }[] }>(
    '/api/dashboard/regional-performance'
  );

// ── Alerts ────────────────────────────────────────────────────────────────────
export const getAlerts = () =>
  apiFetch<{
    alerts: { product_id: string; product: string; stock: number; days_left: number; daily_demand: number; risk_level: string; confidence: number; category: string; region: string }[];
    summary: { critical: number; high: number; medium: number; total: number };
  }>('/api/alerts');

// ── Bundles ───────────────────────────────────────────────────────────────────
export const getBundles = () =>
  apiFetch<{
    bundles: { dead_id: string; hero_id: string; dead_name: string; hero_name: string; dead_category: string; hero_category: string; days_left: number; discount: number; original_price: number; bundle_price: number; savings: number; confidence: number; season: string }[];
    slow_movers_count: number; hero_products_count: number; current_season: string;
  }>('/api/bundles');

// ── Products ──────────────────────────────────────────────────────────────────
export const getProducts = () =>
  apiFetch<{ products: { id: string; name: string }[] }>('/api/products');

export const getDynamicPrice = (productId: string) =>
  apiFetch<{
    product_id: string; product_name: string; base_price: number; competitor_price: number;
    recommended_price: number; price_change_pct: number; daily_demand: number; days_left: number;
    stock: number; model_used: string; confidence: number; rop: number; eoq: number;
    recommendation: { action: string; urgency: string; recommended_quantity: number; reorder_point: number; economic_order_quantity: number; days_of_stock: number; confidence: number };
    category: string; region: string; season: string;
  }>(`/api/pricing/${productId}`);

// ── Inventory Ops ─────────────────────────────────────────────────────────────
export const updateInventory = (data: { product_id: string; operation: string; quantity: number; username: string }) =>
  apiFetch<{ success: boolean; message: string }>('/api/inventory/update', { method: 'POST', body: JSON.stringify(data) });

export const registerProduct = (data: { name: string; category: string; region: string; stock: number; price: number; username: string }) =>
  apiFetch<{ success: boolean; product_id: string; message: string }>('/api/products/register', { method: 'POST', body: JSON.stringify(data) });

// ── History ───────────────────────────────────────────────────────────────────
export const getHistory = (params?: { product_id?: string; category?: string; region?: string; limit?: number }) => {
  const qs = new URLSearchParams();
  if (params?.product_id) qs.set('product_id', params.product_id);
  if (params?.category) qs.set('category', params.category);
  if (params?.region) qs.set('region', params.region);
  if (params?.limit) qs.set('limit', String(params.limit));
  return apiFetch<{ data: Record<string, unknown>[]; total: number; showing: number }>(`/api/history?${qs}`);
};

// ── Users ─────────────────────────────────────────────────────────────────────
export const getUsers = () =>
  apiFetch<{ users: { username: string; role: string; created_at: string; last_login: string }[] }>('/api/users');

export const createUser = (data: { username: string; password: string; role: string }) =>
  apiFetch<{ success: boolean; message: string }>('/api/users', { method: 'POST', body: JSON.stringify(data) });

export const deleteUser = (username: string) =>
  apiFetch<{ success: boolean; message: string }>(`/api/users/${username}`, { method: 'DELETE' });

// ── Audit Log ─────────────────────────────────────────────────────────────────
export const getAuditLog = (limit = 100) =>
  apiFetch<{ logs: { username: string; action: string; resource: string; details: string; timestamp: string }[] }>(
    `/api/audit-log?limit=${limit}`
  );

// ── Season ────────────────────────────────────────────────────────────────────
export const getSeason = () =>
  apiFetch<{ code: number; name: string; emoji: string; months: string; tip: string; demand_multiplier: number; festival: string }>(
    '/api/season'
  );
