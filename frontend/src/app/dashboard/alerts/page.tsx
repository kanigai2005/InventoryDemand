'use client';
import { useEffect, useState } from 'react';
import { getAlerts } from '@/lib/api';

interface Alert {
  product_id: string; product: string; stock: number; days_left: number;
  daily_demand: number; risk_level: string; confidence: number;
  category: string; region: string;
}

interface Summary { critical: number; high: number; medium: number; total: number; }

export default function AlertsPage() {
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [summary, setSummary] = useState<Summary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [filter, setFilter] = useState<'ALL' | 'CRITICAL' | 'HIGH' | 'MEDIUM'>('ALL');

  useEffect(() => {
    getAlerts()
      .then(d => { setAlerts(d.alerts); setSummary(d.summary); })
      .catch(e => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  const filtered = filter === 'ALL' ? alerts : alerts.filter(a => a.risk_level === filter);

  const riskBadge = (level: string) => {
    if (level === 'CRITICAL') return <span className="badge badge-critical">🔴 CRITICAL</span>;
    if (level === 'HIGH') return <span className="badge badge-high">🟡 HIGH</span>;
    return <span className="badge badge-medium">🔵 MEDIUM</span>;
  };

  const daysBar = (days: number) => {
    const pct = Math.min((days / 15) * 100, 100);
    const color = days < 5 ? '#f43f5e' : days < 10 ? '#f59e0b' : '#38bdf8';
    return (
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
        <div className="progress-bar-wrap" style={{ width: 60, height: 5 }}>
          <div className="progress-bar-fill" style={{ width: `${pct}%`, background: color }} />
        </div>
        <span style={{ fontSize: '0.875rem', fontWeight: 700, color }}>{days}d</span>
      </div>
    );
  };

  if (loading) return (
    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', minHeight: '60vh' }}>
      <div style={{ textAlign: 'center' }}><div className="spinner" style={{ margin: '0 auto 1rem' }} /><p style={{ color: 'var(--text-secondary)' }}>Scanning inventory…</p></div>
    </div>
  );

  return (
    <div className="animate-fadeIn">
      <div className="page-header">
        <h1 className="page-title">🚨 <span className="gradient-text">Smart Inventory Alerts</span></h1>
        <p className="page-subtitle">AI-powered stockout predictions with confidence scoring</p>
      </div>

      {error && <div className="alert-banner error" style={{ marginBottom: '1.5rem' }}><span>⚠️</span><span>{error}</span></div>}

      {/* Summary cards */}
      {summary && (
        <div className="stagger" style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '1rem', marginBottom: '2rem' }}>
          {[
            { label: 'Critical', count: summary.critical, color: 'rose', icon: '🔴' },
            { label: 'High Risk', count: summary.high, color: 'amber', icon: '🟡' },
            { label: 'Medium Risk', count: summary.medium, color: 'sky', icon: '🔵' },
            { label: 'Total At-Risk', count: summary.total, color: 'indigo', icon: '⚡' },
          ].map(s => (
            <div key={s.label} className={`metric-card ${s.color}`}>
              <p style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: '0.5rem' }}>{s.label}</p>
              <p style={{ fontSize: '2.25rem', fontWeight: 800, lineHeight: 1 }}>{s.icon} {s.count}</p>
            </div>
          ))}
        </div>
      )}

      {alerts.length === 0 && !error ? (
        <div className="glass-card-static" style={{ padding: '3rem', textAlign: 'center' }}>
          <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>✅</div>
          <h3 style={{ fontWeight: 700, marginBottom: '0.5rem' }}>All Clear!</h3>
          <p style={{ color: 'var(--text-secondary)' }}>Stock levels are healthy. No stockout risks detected.</p>
        </div>
      ) : (
        <div className="glass-card-static" style={{ padding: '1.5rem' }}>
          {/* Filter tabs */}
          <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1.5rem', flexWrap: 'wrap' }}>
            {(['ALL', 'CRITICAL', 'HIGH', 'MEDIUM'] as const).map(f => (
              <button
                key={f}
                onClick={() => setFilter(f)}
                className={filter === f ? 'btn-primary' : 'btn-ghost'}
                style={{ padding: '0.5rem 1rem', fontSize: '0.8rem' }}
              >
                {f === 'ALL' ? `All (${alerts.length})` :
                 f === 'CRITICAL' ? `🔴 Critical (${summary?.critical ?? 0})` :
                 f === 'HIGH' ? `🟡 High (${summary?.high ?? 0})` :
                 `🔵 Medium (${summary?.medium ?? 0})`}
              </button>
            ))}
          </div>

          <div style={{ overflowX: 'auto' }}>
            <table className="data-table">
              <thead>
                <tr>
                  <th>Risk</th>
                  <th>Product</th>
                  <th>Category</th>
                  <th>Region</th>
                  <th>Stock</th>
                  <th>Days Left</th>
                  <th>Daily Demand</th>
                  <th>AI Confidence</th>
                </tr>
              </thead>
              <tbody>
                {filtered.map(a => (
                  <tr key={a.product_id}>
                    <td>{riskBadge(a.risk_level)}</td>
                    <td style={{ fontWeight: 600, color: 'var(--text-primary)' }}>
                      <div>{a.product}</div>
                      <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>{a.product_id}</div>
                    </td>
                    <td><span className="badge badge-indigo">{a.category}</span></td>
                    <td style={{ color: 'var(--text-secondary)' }}>{a.region}</td>
                    <td style={{ fontWeight: 600 }}>{a.stock.toLocaleString('en-IN')}</td>
                    <td>{daysBar(a.days_left)}</td>
                    <td style={{ color: '#a5b4fc' }}>{a.daily_demand.toFixed(2)}/day</td>
                    <td>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                        <div className="progress-bar-wrap" style={{ width: 50, height: 5 }}>
                          <div className="progress-bar-fill" style={{ width: `${a.confidence}%`, background: 'linear-gradient(90deg,#6366f1,#8b5cf6)' }} />
                        </div>
                        <span style={{ fontSize: '0.8rem', color: '#a5b4fc', fontWeight: 600 }}>{a.confidence.toFixed(1)}%</span>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
