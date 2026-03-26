'use client';
import { useEffect, useState } from 'react';
import { getDashboardSummary, getCategoryHealth, getRegionalPerformance, getSeason } from '@/lib/api';
import { useAuth } from '@/context/AuthContext';

interface Summary {
  total_products: number; total_records: number; slow_movers: number;
  hero_products: number; current_season: string; season_emoji: string;
  total_users: number; today_actions: number;
}

interface CategoryHealth {
  category: string; avg_stock: number; avg_daily_sales: number;
  turnover_ratio: number; health_score: number;
}

interface RegionalData {
  region: string; avg_stock_level: number; total_units_sold: number; products: number;
}

interface SeasonData {
  name: string; emoji: string; months: string; tip: string; demand_multiplier: number; festival: string;
}

function MetricCard({ icon, label, value, sub, color }: { icon: string; label: string; value: string | number; sub?: string; color: string }) {
  return (
    <div className={`metric-card ${color}`} style={{ cursor: 'default' }}>
      <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between' }}>
        <div>
          <p style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: '0.5rem' }}>{label}</p>
          <p style={{ fontSize: '2rem', fontWeight: 800, color: 'var(--text-primary)', lineHeight: 1 }}>{value}</p>
          {sub && <p style={{ fontSize: '0.775rem', color: 'var(--text-secondary)', marginTop: '0.4rem' }}>{sub}</p>}
        </div>
        <span style={{ fontSize: '2rem', opacity: 0.8 }}>{icon}</span>
      </div>
    </div>
  );
}

export default function DashboardPage() {
  const { user } = useAuth();
  const [summary, setSummary] = useState<Summary | null>(null);
  const [categories, setCategories] = useState<CategoryHealth[]>([]);
  const [regions, setRegions] = useState<RegionalData[]>([]);
  const [season, setSeason] = useState<SeasonData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    Promise.all([getDashboardSummary(), getCategoryHealth(), getRegionalPerformance(), getSeason()])
      .then(([s, c, r, se]) => {
        setSummary(s);
        setCategories(c.data);
        setRegions(r.data);
        setSeason(se);
      })
      .catch(e => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return (
    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', minHeight: '60vh' }}>
      <div style={{ textAlign: 'center' }}>
        <div className="spinner" style={{ margin: '0 auto 1rem' }} />
        <p style={{ color: 'var(--text-secondary)' }}>Loading dashboard…</p>
      </div>
    </div>
  );

  if (error) return (
    <div style={{ padding: '2rem' }}>
      <div className="alert-banner error" style={{ maxWidth: 500 }}>
        <span>⚠️</span>
        <div>
          <strong>Backend not reachable</strong>
          <p style={{ marginTop: 4, fontWeight: 400 }}>{error}. Make sure the FastAPI server is running on port 8000.</p>
        </div>
      </div>
    </div>
  );

  const healthColor = (score: number) =>
    score >= 70 ? '#10b981' : score >= 40 ? '#f59e0b' : '#f43f5e';

  return (
    <div className="animate-fadeIn">
      {/* Header */}
      <div className="page-header" style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', flexWrap: 'wrap', gap: '1rem' }}>
        <div>
          <h1 className="page-title">
            <span className="gradient-text">Inventory Dashboard</span>
          </h1>
          <p className="page-subtitle">
            Welcome back, <strong style={{ color: 'var(--text-primary)' }}>{user?.username}</strong> · {new Date().toLocaleDateString('en-IN', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' })}
          </p>
        </div>

        {season && (
          <div className="glass-card-static" style={{ padding: '0.875rem 1.25rem', display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
            <span style={{ fontSize: '2rem' }}>{season.emoji}</span>
            <div>
              <div style={{ fontWeight: 700, fontSize: '0.9rem' }}>{season.name} Season</div>
              <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>{season.festival} · {season.months}</div>
              <div style={{ fontSize: '0.72rem', color: '#10b981', marginTop: 2 }}>
                {season.demand_multiplier > 1 ? `↑ ${((season.demand_multiplier - 1) * 100).toFixed(0)}% demand boost` : 'Normal demand'}
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Season tip */}
      {season && (
        <div className="alert-banner info" style={{ marginBottom: '1.5rem' }}>
          <span>💡</span>
          <span><strong>Seasonal Insight:</strong> {season.tip}</span>
        </div>
      )}

      {/* KPI Grid */}
      <div className="stagger" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1rem', marginBottom: '2rem' }}>
        <MetricCard icon="📦" label="Total Products" value={summary?.total_products ?? 0} sub="registered in system" color="indigo" />
        <MetricCard icon="📈" label="Data Records" value={summary?.total_records?.toLocaleString('en-IN') ?? 0} sub="transaction history" color="sky" />
        <MetricCard icon="⚠️" label="Slow Movers" value={summary?.slow_movers ?? 0} sub="30+ days of stock" color="amber" />
        <MetricCard icon="🚀" label="Hero Products" value={summary?.hero_products ?? 0} sub="fast-selling items" color="emerald" />
        <MetricCard icon="👥" label="Total Users" value={summary?.total_users ?? 0} sub="active accounts" color="rose" />
        <MetricCard icon="🕐" label="Today's Actions" value={summary?.today_actions ?? 0} sub="audit events" color="orange" />
      </div>

      {/* Bottom Grid */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem', flexWrap: 'wrap' }}>
        {/* Category Health */}
        <div className="glass-card-static" style={{ padding: '1.5rem' }}>
          <h3 style={{ fontWeight: 700, fontSize: '1rem', marginBottom: '1.25rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <span>🏷️</span> Category Health Score
          </h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.875rem' }}>
            {categories.map(cat => (
              <div key={cat.category}>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.35rem' }}>
                  <span style={{ fontSize: '0.875rem', fontWeight: 500 }}>{cat.category}</span>
                  <span style={{ fontSize: '0.875rem', fontWeight: 700, color: healthColor(cat.health_score) }}>
                    {cat.health_score.toFixed(1)}%
                  </span>
                </div>
                <div className="progress-bar-wrap">
                  <div className="progress-bar-fill" style={{
                    width: `${cat.health_score}%`,
                    background: `linear-gradient(90deg, ${healthColor(cat.health_score)}, ${healthColor(cat.health_score)}88)`,
                  }} />
                </div>
                <div style={{ display: 'flex', gap: '1rem', marginTop: '0.25rem' }}>
                  <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>Avg Stock: {cat.avg_stock.toFixed(0)}</span>
                  <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>Daily Sales: {cat.avg_daily_sales.toFixed(1)}</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Regional Performance */}
        <div className="glass-card-static" style={{ padding: '1.5rem' }}>
          <h3 style={{ fontWeight: 700, fontSize: '1rem', marginBottom: '1.25rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <span>🗺️</span> Regional Performance
          </h3>
          <table className="data-table">
            <thead>
              <tr>
                <th>Region</th>
                <th>Avg Stock</th>
                <th>Units Sold</th>
                <th>Products</th>
              </tr>
            </thead>
            <tbody>
              {regions.map(r => (
                <tr key={r.region}>
                  <td style={{ fontWeight: 600, color: 'var(--text-primary)' }}>{r.region}</td>
                  <td>{r.avg_stock_level.toFixed(0)}</td>
                  <td style={{ color: '#10b981', fontWeight: 600 }}>{r.total_units_sold.toLocaleString('en-IN')}</td>
                  <td><span className="badge badge-indigo">{r.products}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
