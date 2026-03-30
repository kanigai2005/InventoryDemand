'use client';
import { useEffect, useState } from 'react';
import { getDashboardSummary, getCategoryHealth } from '@/lib/api';
import { useAuth } from '@/context/AuthContext';

interface Summary {
  total_products: number;
  total_records: number;
  slow_movers: number;
}

interface CategoryHealth {
  category: string;
  avg_stock: number;
  avg_daily_sales: number;
  health_score: number;
}

// ── Simple SVG Bar Chart ──────────────────────────────────────────────────────
function BarChart({ data }: { data: CategoryHealth[] }) {
  if (!data.length) return null;

  const barW = 36;
  const gap = 28;
  const chartH = 220;
  const paddingX = 60;
  const paddingY = 30;
  const totalW = paddingX * 2 + data.length * (barW * 2 + gap + 20);

  const maxVal = Math.max(...data.flatMap(d => [d.avg_stock, d.avg_daily_sales]), 1);
  const scale = (v: number) => (v / maxVal) * chartH;

  return (
    <div style={{ overflowX: 'auto', width: '100%' }}>
      <svg
        viewBox={`0 0 ${totalW} ${chartH + paddingY + 60}`}
        width="100%"
        style={{ minWidth: Math.min(totalW, 600) }}
      >
        {/* Y grid lines */}
        {[0, 0.25, 0.5, 0.75, 1].map(frac => {
          const y = paddingY + chartH - frac * chartH;
          return (
            <g key={frac}>
              <line x1={paddingX - 8} y1={y} x2={totalW - paddingX + 8} y2={y}
                stroke="rgba(255,255,255,0.07)" strokeWidth={1} />
              <text x={paddingX - 12} y={y + 4} textAnchor="end"
                fontSize={10} fill="rgba(255,255,255,0.35)">
                {Math.round(frac * maxVal)}
              </text>
            </g>
          );
        })}

        {/* Bars */}
        {data.map((d, i) => {
          const x = paddingX + i * (barW * 2 + gap + 20);
          const stockH = scale(d.avg_stock);
          const salesH = scale(d.avg_daily_sales);
          return (
            <g key={d.category}>
              {/* Stock bar */}
              <rect
                x={x} y={paddingY + chartH - stockH}
                width={barW} height={stockH} rx={4}
                fill="url(#stockGrad)" opacity={0.9}
              />
              {/* Sales bar */}
              <rect
                x={x + barW + 4} y={paddingY + chartH - salesH}
                width={barW} height={salesH} rx={4}
                fill="url(#salesGrad)" opacity={0.9}
              />
              {/* Category label */}
              <text
                x={x + barW + 2} y={paddingY + chartH + 18}
                textAnchor="middle" fontSize={10}
                fill="rgba(255,255,255,0.55)"
              >
                {d.category.length > 9 ? d.category.slice(0, 9) + '…' : d.category}
              </text>
            </g>
          );
        })}

        {/* Legend */}
        <rect x={paddingX} y={paddingY + chartH + 36} width={12} height={12} rx={3} fill="url(#stockGrad)" />
        <text x={paddingX + 16} y={paddingY + chartH + 46} fontSize={11} fill="rgba(255,255,255,0.6)">Avg Stock</text>
        <rect x={paddingX + 90} y={paddingY + chartH + 36} width={12} height={12} rx={3} fill="url(#salesGrad)" />
        <text x={paddingX + 106} y={paddingY + chartH + 46} fontSize={11} fill="rgba(255,255,255,0.6)">Avg Daily Sales</text>

        <defs>
          <linearGradient id="stockGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#6366f1" />
            <stop offset="100%" stopColor="#4f46e5" />
          </linearGradient>
          <linearGradient id="salesGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#10b981" />
            <stop offset="100%" stopColor="#059669" />
          </linearGradient>
        </defs>
      </svg>
    </div>
  );
}

// ── Page ──────────────────────────────────────────────────────────────────────
export default function DashboardPage() {
  const { user } = useAuth();
  const [summary, setSummary] = useState<Summary | null>(null);
  const [categories, setCategories] = useState<CategoryHealth[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    Promise.all([getDashboardSummary(), getCategoryHealth()])
      .then(([s, c]) => {
        setSummary(s);
        setCategories(c.data);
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

  return (
    <div className="animate-fadeIn" style={{ maxWidth: 900, margin: '0 auto' }}>
      {/* Header */}
      <div style={{ marginBottom: '2rem' }}>
        <h1 style={{ fontSize: '1.6rem', fontWeight: 700, color: 'var(--text-primary)', marginBottom: '0.25rem' }}>
          Dashboard
        </h1>
        <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>
          Welcome back, <strong style={{ color: 'var(--text-primary)' }}>{user?.username}</strong>
        </p>
      </div>

      {/* KPI Row */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '1rem', marginBottom: '2rem' }}>
        {[
          { icon: '📦', label: 'Total Products', value: summary?.total_products ?? 0 },
          { icon: '📋', label: 'Total Records', value: (summary?.total_records ?? 0).toLocaleString('en-IN') },
          { icon: '⚠️', label: 'Slow Movers', value: summary?.slow_movers ?? 0 },
        ].map(({ icon, label, value }) => (
          <div key={label} className="glass-card-static" style={{ padding: '1.25rem 1.5rem', display: 'flex', alignItems: 'center', gap: '1rem' }}>
            <span style={{ fontSize: '1.75rem' }}>{icon}</span>
            <div>
              <p style={{ fontSize: '0.72rem', fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>{label}</p>
              <p style={{ fontSize: '1.6rem', fontWeight: 800, color: 'var(--text-primary)', lineHeight: 1.1 }}>{value}</p>
            </div>
          </div>
        ))}
      </div>

      {/* Chart Card */}
      <div className="glass-card-static" style={{ padding: '1.75rem' }}>
        <h2 style={{ fontSize: '0.95rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '1.5rem' }}>
          📊 Sales &amp; Stock Report — by Category
        </h2>
        <BarChart data={categories} />
      </div>
    </div>
  );
}
