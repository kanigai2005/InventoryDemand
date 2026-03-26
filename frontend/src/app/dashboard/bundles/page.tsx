'use client';
import { useEffect, useState } from 'react';
import { getBundles } from '@/lib/api';

interface Bundle {
  dead_id: string; hero_id: string; dead_name: string; hero_name: string;
  dead_category: string; hero_category: string; days_left: number;
  discount: number; original_price: number; bundle_price: number;
  savings: number; confidence: number; season: string;
}

export default function BundlesPage() {
  const [bundles, setBundles] = useState<Bundle[]>([]);
  const [meta, setMeta] = useState<{ slow_movers_count: number; hero_products_count: number; current_season: string } | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [expanded, setExpanded] = useState<number | null>(null);

  useEffect(() => {
    getBundles()
      .then(d => { setBundles(d.bundles); setMeta({ slow_movers_count: d.slow_movers_count, hero_products_count: d.hero_products_count, current_season: d.current_season }); })
      .catch(e => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  const confidenceColor = (c: number) => c > 80 ? '#10b981' : c > 60 ? '#f59e0b' : '#f43f5e';
  const confidenceLabel = (c: number) => c > 80 ? '✅ High Confidence' : c > 60 ? '⚠️ Medium Confidence' : '❓ Low Confidence';

  if (loading) return (
    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', minHeight: '60vh' }}>
      <div style={{ textAlign: 'center' }}><div className="spinner" style={{ margin: '0 auto 1rem' }} /><p style={{ color: 'var(--text-secondary)' }}>Analyzing inventory for bundles…</p></div>
    </div>
  );

  return (
    <div className="animate-fadeIn">
      <div className="page-header">
        <h1 className="page-title">🧩 <span className="gradient-text">Bundle Optimizer</span></h1>
        <p className="page-subtitle">Climate-adaptive dead capital recovery — pair slow movers with seasonal heroes</p>
      </div>

      {error && <div className="alert-banner error" style={{ marginBottom: '1.5rem' }}><span>⚠️</span><span>{error}</span></div>}

      {/* Stats */}
      {meta && (
        <div className="stagger" style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '1rem', marginBottom: '2rem' }}>
          <div className="metric-card amber">
            <p style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: '0.5rem' }}>Dead Capital</p>
            <p style={{ fontSize: '2rem', fontWeight: 800 }}>⚠️ {meta.slow_movers_count}</p>
            <p style={{ fontSize: '0.775rem', color: 'var(--text-secondary)', marginTop: '0.4rem' }}>slow-moving products</p>
          </div>
          <div className="metric-card emerald">
            <p style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: '0.5rem' }}>Hero Products</p>
            <p style={{ fontSize: '2rem', fontWeight: 800 }}>🚀 {meta.hero_products_count}</p>
            <p style={{ fontSize: '0.775rem', color: 'var(--text-secondary)', marginTop: '0.4rem' }}>fast-moving items</p>
          </div>
          <div className="metric-card indigo">
            <p style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: '0.5rem' }}>Current Season</p>
            <p style={{ fontSize: '1.5rem', fontWeight: 800 }}>{meta.current_season}</p>
            <p style={{ fontSize: '0.775rem', color: 'var(--text-secondary)', marginTop: '0.4rem' }}>demand context</p>
          </div>
        </div>
      )}

      {bundles.length === 0 && !error ? (
        <div className="glass-card-static" style={{ padding: '3rem', textAlign: 'center' }}>
          <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>📊</div>
          <h3 style={{ fontWeight: 700, marginBottom: '0.5rem' }}>No Bundle Opportunities</h3>
          <p style={{ color: 'var(--text-secondary)' }}>Record more sales data to unlock bundle recommendations.</p>
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          {bundles.map((b, idx) => (
            <div
              key={idx}
              className="glass-card"
              style={{ padding: '1.5rem', cursor: 'pointer' }}
              onClick={() => setExpanded(expanded === idx ? null : idx)}
            >
              <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', gap: '1rem' }}>
                {/* Bundle title */}
                <div style={{ flex: 1 }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '0.5rem', flexWrap: 'wrap' }}>
                    <span style={{ fontWeight: 700, fontSize: '1rem', color: 'var(--text-primary)' }}>🎯 {b.dead_name}</span>
                    <span style={{ color: 'var(--text-muted)', fontSize: '1.25rem' }}>+</span>
                    <span style={{ fontWeight: 700, fontSize: '1rem', color: '#10b981' }}>{b.hero_name}</span>
                  </div>
                  <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
                    <span className="badge badge-critical" style={{ fontSize: '0.7rem' }}>⚠️ {b.days_left}d stock left</span>
                    <span className="badge badge-low" style={{ fontSize: '0.7rem' }}>🏷️ {b.dead_category}</span>
                    <span className="badge badge-indigo" style={{ fontSize: '0.7rem' }}>{b.season}</span>
                  </div>
                </div>

                {/* Pricing */}
                <div style={{ textAlign: 'right', flexShrink: 0, minWidth: 160 }}>
                  <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', textDecoration: 'line-through' }}>₹{b.original_price.toFixed(2)}</div>
                  <div style={{ fontSize: '1.75rem', fontWeight: 800, color: '#10b981', lineHeight: 1 }}>₹{b.bundle_price.toFixed(2)}</div>
                  <div style={{ fontSize: '0.8rem', color: '#f59e0b', fontWeight: 600 }}>Save ₹{b.savings.toFixed(2)} ({b.discount}% off)</div>
                </div>

                {/* Confidence badge */}
                <div style={{
                  padding: '0.5rem 1rem', borderRadius: 10, flexShrink: 0, textAlign: 'center', minWidth: 120,
                  background: `${confidenceColor(b.confidence)}15`,
                  border: `1px solid ${confidenceColor(b.confidence)}40`,
                }}>
                  <div style={{ fontSize: '1.25rem', fontWeight: 800, color: confidenceColor(b.confidence) }}>{b.confidence.toFixed(0)}%</div>
                  <div style={{ fontSize: '0.7rem', color: confidenceColor(b.confidence), fontWeight: 600 }}>{confidenceLabel(b.confidence)}</div>
                </div>
              </div>

              {/* Expanded details */}
              {expanded === idx && (
                <div style={{ marginTop: '1.25rem', paddingTop: '1.25rem', borderTop: '1px solid var(--border)' }} className="animate-fadeIn">
                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem' }}>
                    <div>
                      <h4 style={{ fontWeight: 700, marginBottom: '0.75rem', color: '#f43f5e' }}>🔴 Slow Mover Details</h4>
                      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem', fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
                        <div>📦 Product: <strong style={{ color: 'var(--text-primary)' }}>{b.dead_name}</strong></div>
                        <div>⏳ Stock Will Last: <strong style={{ color: '#f43f5e' }}>{b.days_left} days</strong></div>
                        <div>🏷️ Category: <strong style={{ color: 'var(--text-primary)' }}>{b.dead_category}</strong></div>
                      </div>
                    </div>
                    <div>
                      <h4 style={{ fontWeight: 700, marginBottom: '0.75rem', color: '#10b981' }}>🟢 Hero Product Details</h4>
                      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem', fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
                        <div>🚀 Product: <strong style={{ color: 'var(--text-primary)' }}>{b.hero_name}</strong></div>
                        <div>📈 Trending in: <strong style={{ color: '#10b981' }}>{b.season}</strong></div>
                        <div>🏷️ Category: <strong style={{ color: 'var(--text-primary)' }}>{b.hero_category}</strong></div>
                      </div>
                    </div>
                  </div>
                  <div className="alert-banner info" style={{ marginTop: '1rem' }}>
                    <span>🧠</span>
                    <span>
                      <strong>AI Strategy:</strong> {b.dead_name} has {b.days_left} days of stock remaining.
                      Bundle with {b.hero_name} (trending in {b.season}) to recover <strong>₹{b.savings.toFixed(0)}</strong> per bundle sold.
                    </span>
                  </div>
                </div>
              )}

              <div style={{ marginTop: '0.75rem', fontSize: '0.72rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '0.25rem' }}>
                <span>{expanded === idx ? '▼' : '▶'}</span>
                <span>{expanded === idx ? 'Collapse' : 'Expand for strategy details'}</span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
