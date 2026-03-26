'use client';
import { useEffect, useState } from 'react';
import { getProducts, getDynamicPrice } from '@/lib/api';

interface Product { id: string; name: string; }
interface PriceData {
  product_id: string; product_name: string; base_price: number; competitor_price: number;
  recommended_price: number; price_change_pct: number; daily_demand: number; days_left: number;
  stock: number; model_used: string; confidence: number; rop: number; eoq: number;
  recommendation: { action: string; urgency: string; recommended_quantity: number; reorder_point: number; economic_order_quantity: number; days_of_stock: number; confidence: number };
  category: string; region: string; season: string;
}

export default function PricingPage() {
  const [products, setProducts] = useState<Product[]>([]);
  const [selectedId, setSelectedId] = useState('');
  const [data, setData] = useState<PriceData | null>(null);
  const [loading, setLoading] = useState(false);
  const [prodLoading, setProdLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    getProducts()
      .then(d => { setProducts(d.products); if (d.products[0]) setSelectedId(d.products[0].id); })
      .catch(e => setError(e.message))
      .finally(() => setProdLoading(false));
  }, []);

  const analyze = async () => {
    if (!selectedId) return;
    setLoading(true); setError('');
    try { setData(await getDynamicPrice(selectedId)); }
    catch (e: unknown) { setError(e instanceof Error ? e.message : 'Error'); }
    finally { setLoading(false); }
  };

  const priceColor = (pct: number) => pct > 5 ? '#f43f5e' : pct < -5 ? '#10b981' : '#38bdf8';
  const priceLabel = (pct: number) => pct > 5 ? '⬆️ Price Increase' : pct < -5 ? '⬇️ Price Decrease' : '↔️ Price Stable';
  const urgencyColor = (u: string) => ({ CRITICAL: '#f43f5e', HIGH: '#f59e0b', MEDIUM: '#38bdf8', LOW: '#10b981', NONE: '#10b981' }[u] ?? '#6366f1');

  return (
    <div className="animate-fadeIn">
      <div className="page-header">
        <h1 className="page-title">💰 <span className="gradient-text">Dynamic Pricing Engine</span></h1>
        <p className="page-subtitle">AI-powered pricing based on inventory pressure, demand velocity and seasonality</p>
      </div>

      {error && <div className="alert-banner error" style={{ marginBottom: '1.5rem' }}><span>⚠️</span><span>{error}</span></div>}

      {/* Selector */}
      <div className="glass-card-static" style={{ padding: '1.5rem', marginBottom: '1.5rem' }}>
        <h3 style={{ fontWeight: 700, marginBottom: '1rem' }}>Select Product</h3>
        <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap' }}>
          <div style={{ flex: 1, minWidth: 240, position: 'relative' }}>
            <select
              id="product-select"
              className="select-field"
              value={selectedId}
              onChange={e => setSelectedId(e.target.value)}
              disabled={prodLoading}
            >
              {products.map(p => <option key={p.id} value={p.id}>{p.name} ({p.id})</option>)}
            </select>
            <span style={{ position: 'absolute', right: '0.875rem', top: '50%', transform: 'translateY(-50%)', pointerEvents: 'none', color: 'var(--text-muted)' }}>▾</span>
          </div>
          <button id="analyze-btn" className="btn-primary" onClick={analyze} disabled={loading || prodLoading} style={{ padding: '0.75rem 2rem' }}>
            {loading ? <><span className="spinner" style={{ width: 16, height: 16, borderWidth: 2 }} /> Analyzing…</> : <><span>🤖</span> Analyze Price</>}
          </button>
        </div>
      </div>

      {/* Results */}
      {data && (
        <div className="animate-fadeInUp">
          {/* Price cards row */}
          <div className="stagger" style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '1rem', marginBottom: '1.5rem' }}>
            <div className="metric-card sky">
              <p style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: '0.5rem' }}>Base Price</p>
              <p style={{ fontSize: '2.25rem', fontWeight: 800 }}>₹{data.base_price.toFixed(2)}</p>
            </div>
            <div className="metric-card amber">
              <p style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: '0.5rem' }}>Competitor Price</p>
              <p style={{ fontSize: '2.25rem', fontWeight: 800 }}>₹{data.competitor_price.toFixed(2)}</p>
            </div>
            <div className="metric-card emerald">
              <p style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: '0.5rem' }}>AI Recommended</p>
              <p style={{ fontSize: '2.25rem', fontWeight: 800, color: '#10b981' }}>₹{data.recommended_price.toFixed(2)}</p>
              <p style={{ fontSize: '0.875rem', fontWeight: 600, color: priceColor(data.price_change_pct), marginTop: '0.25rem' }}>
                {priceLabel(data.price_change_pct)} ({data.price_change_pct > 0 ? '+' : ''}{data.price_change_pct.toFixed(1)}%)
              </p>
            </div>
          </div>

          {/* Explanation banner */}
          <div className={`alert-banner ${data.price_change_pct > 5 ? 'error' : data.price_change_pct < -5 ? 'success' : 'info'}`} style={{ marginBottom: '1.5rem' }}>
            <span>{data.price_change_pct > 5 ? '📈' : data.price_change_pct < -5 ? '📉' : '⚖️'}</span>
            <span>
              {data.price_change_pct > 5
                ? `High demand + low stock (${data.days_left}d remaining) → Premium pricing recommended`
                : data.price_change_pct < -5
                  ? `Excess inventory (${data.days_left}d of stock) → Discount to accelerate movement`
                  : `Supply and demand balanced → Maintain current pricing`}
            </span>
          </div>

          {/* Details grid */}
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem' }}>
            {/* Inventory metrics */}
            <div className="glass-card-static" style={{ padding: '1.5rem' }}>
              <h3 style={{ fontWeight: 700, marginBottom: '1.25rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>📦 Inventory Metrics</h3>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.875rem', fontSize: '0.875rem' }}>
                {[
                  { label: 'Current Stock', value: data.stock.toLocaleString('en-IN') + ' units', icon: '📦' },
                  { label: 'Daily Demand', value: data.daily_demand.toFixed(2) + ' units/day', icon: '📈' },
                  { label: 'Days of Stock', value: data.days_left.toFixed(1) + ' days', icon: '⏳' },
                  { label: 'Reorder Point (ROP)', value: data.rop.toFixed(0) + ' units', icon: '🔔' },
                  { label: 'Econ. Order Qty (EOQ)', value: data.eoq.toFixed(0) + ' units', icon: '📐' },
                  { label: 'Season', value: data.season, icon: '🌤️' },
                  { label: 'Model Used', value: data.model_used.toUpperCase(), icon: '🤖' },
                ].map(item => (
                  <div key={item.label} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '0.5rem 0', borderBottom: '1px solid rgba(255,255,255,0.04)' }}>
                    <span style={{ color: 'var(--text-muted)' }}>{item.icon} {item.label}</span>
                    <span style={{ fontWeight: 600, color: 'var(--text-primary)' }}>{item.value}</span>
                  </div>
                ))}
              </div>

              {/* Confidence */}
              <div style={{ marginTop: '1.25rem' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.35rem' }}>
                  <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>AI Prediction Confidence</span>
                  <span style={{ fontSize: '0.8rem', fontWeight: 700, color: '#a5b4fc' }}>{data.confidence.toFixed(1)}%</span>
                </div>
                <div className="progress-bar-wrap">
                  <div className="progress-bar-fill" style={{ width: `${data.confidence}%`, background: 'linear-gradient(90deg,#6366f1,#8b5cf6)' }} />
                </div>
              </div>
            </div>

            {/* Recommendation */}
            <div className="glass-card-static" style={{ padding: '1.5rem' }}>
              <h3 style={{ fontWeight: 700, marginBottom: '1.25rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>🎯 AI Recommendation</h3>
              <div style={{
                padding: '1.25rem', borderRadius: 12,
                background: `${urgencyColor(data.recommendation.urgency)}12`,
                border: `1px solid ${urgencyColor(data.recommendation.urgency)}35`,
                marginBottom: '1.25rem',
              }}>
                <div style={{ fontSize: '1.1rem', fontWeight: 700, marginBottom: '0.5rem', color: urgencyColor(data.recommendation.urgency) }}>
                  {data.recommendation.action}
                </div>
                <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
                  Urgency: <span style={{ fontWeight: 600, color: urgencyColor(data.recommendation.urgency) }}>{data.recommendation.urgency}</span>
                </div>
              </div>

              {data.recommendation.recommended_quantity > 0 && (
                <div style={{ padding: '1rem', borderRadius: 10, background: 'rgba(99,102,241,0.08)', border: '1px solid rgba(99,102,241,0.2)' }}>
                  <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: '0.4rem' }}>Recommended Order Quantity</div>
                  <div style={{ fontSize: '2rem', fontWeight: 800, color: '#a5b4fc' }}>{data.recommendation.recommended_quantity} units</div>
                </div>
              )}

              <div style={{ marginTop: '1.25rem', display: 'flex', flexDirection: 'column', gap: '0.625rem', fontSize: '0.85rem' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <span style={{ color: 'var(--text-muted)' }}>Category</span>
                  <span className="badge badge-indigo">{data.category}</span>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <span style={{ color: 'var(--text-muted)' }}>Region</span>
                  <span style={{ color: 'var(--text-primary)', fontWeight: 600 }}>{data.region}</span>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <span style={{ color: 'var(--text-muted)' }}>Forecast Confidence</span>
                  <span style={{ color: '#a5b4fc', fontWeight: 600 }}>{data.recommendation.confidence.toFixed(1)}%</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
