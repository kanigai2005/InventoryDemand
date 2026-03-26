'use client';
import { useEffect, useState, FormEvent } from 'react';
import { getProducts, updateInventory } from '@/lib/api';
import { useAuth } from '@/context/AuthContext';

interface Product { id: string; name: string; }

export default function InventoryPage() {
  const { user } = useAuth();
  const [products, setProducts] = useState<Product[]>([]);
  const [selectedId, setSelectedId] = useState('');
  const [operation, setOperation] = useState<'add' | 'sale'>('add');
  const [quantity, setQuantity] = useState(1);
  const [loading, setLoading] = useState(false);
  const [prodLoading, setProdLoading] = useState(true);
  const [success, setSuccess] = useState('');
  const [error, setError] = useState('');

  useEffect(() => {
    getProducts()
      .then(d => { setProducts(d.products); if (d.products[0]) setSelectedId(d.products[0].id); })
      .catch(e => setError(e.message))
      .finally(() => setProdLoading(false));
  }, []);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setLoading(true); setSuccess(''); setError('');
    try {
      const res = await updateInventory({ product_id: selectedId, operation, quantity, username: user?.username ?? 'system' });
      setSuccess(res.message);
      setQuantity(1);
    } catch (e: unknown) { setError(e instanceof Error ? e.message : 'Error'); }
    finally { setLoading(false); }
  };

  const selectedProduct = products.find(p => p.id === selectedId);

  return (
    <div className="animate-fadeIn">
      <div className="page-header">
        <h1 className="page-title">📦 <span className="gradient-text">Stock Operations</span></h1>
        <p className="page-subtitle">Add stock or record sales — all changes are audit-logged</p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem', alignItems: 'start' }}>
        {/* Form */}
        <div className="glass-card-static" style={{ padding: '2rem' }}>
          <h3 style={{ fontWeight: 700, marginBottom: '1.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            📝 Update Inventory
          </h3>

          {success && <div className="alert-banner success" style={{ marginBottom: '1.25rem' }}><span>✅</span><span>{success}</span></div>}
          {error && <div className="alert-banner error" style={{ marginBottom: '1.25rem' }}><span>⚠️</span><span>{error}</span></div>}

          <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
            <div>
              <label style={{ display: 'block', fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '0.5rem', textTransform: 'uppercase', letterSpacing: '0.06em' }}>
                Product
              </label>
              <div style={{ position: 'relative' }}>
                <select id="stock-product" className="select-field" value={selectedId} onChange={e => setSelectedId(e.target.value)} disabled={prodLoading}>
                  {products.map(p => <option key={p.id} value={p.id}>{p.name} ({p.id})</option>)}
                </select>
                <span style={{ position: 'absolute', right: '0.875rem', top: '50%', transform: 'translateY(-50%)', pointerEvents: 'none', color: 'var(--text-muted)' }}>▾</span>
              </div>
            </div>

            <div>
              <label style={{ display: 'block', fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.06em' }}>
                Operation
              </label>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.75rem' }}>
                {[
                  { value: 'add', label: '➕ Add Stock', desc: 'Received from supplier', color: '#10b981' },
                  { value: 'sale', label: '🛒 Record Sale', desc: 'Units sold to customer', color: '#6366f1' },
                ].map(opt => (
                  <button
                    key={opt.value}
                    type="button"
                    id={`op-${opt.value}`}
                    onClick={() => setOperation(opt.value as 'add' | 'sale')}
                    style={{
                      padding: '1rem',
                      borderRadius: 12,
                      border: `2px solid ${operation === opt.value ? opt.color : 'rgba(255,255,255,0.08)'}`,
                      background: operation === opt.value ? `${opt.color}15` : 'rgba(255,255,255,0.02)',
                      cursor: 'pointer',
                      textAlign: 'left',
                      transition: 'all 0.2s',
                    }}
                  >
                    <div style={{ fontWeight: 700, color: operation === opt.value ? opt.color : 'var(--text-secondary)', fontSize: '0.9rem' }}>{opt.label}</div>
                    <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)', marginTop: '0.25rem' }}>{opt.desc}</div>
                  </button>
                ))}
              </div>
            </div>

            <div>
              <label style={{ display: 'block', fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '0.5rem', textTransform: 'uppercase', letterSpacing: '0.06em' }}>
                Quantity
              </label>
              <input
                id="stock-qty"
                type="number"
                className="input-field"
                value={quantity}
                min={1}
                onChange={e => setQuantity(Number(e.target.value))}
                required
              />
            </div>

            <button id="stock-submit" type="submit" className={operation === 'add' ? 'btn-primary' : 'btn-primary'} disabled={loading} style={{
              background: operation === 'add' ? 'linear-gradient(135deg,#10b981,#06d6a0)' : 'linear-gradient(135deg,#6366f1,#8b5cf6)',
              justifyContent: 'center', padding: '0.875rem',
            }}>
              {loading
                ? <><span className="spinner" style={{ width: 18, height: 18, borderWidth: 2 }} /> Updating…</>
                : operation === 'add' ? '➕ Add Stock' : '🛒 Record Sale'}
            </button>
          </form>
        </div>

        {/* Info panel */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          {selectedProduct && (
            <div className="glass-card-static" style={{ padding: '1.5rem' }}>
              <h4 style={{ fontWeight: 700, marginBottom: '1rem', color: 'var(--text-secondary)', fontSize: '0.8rem', textTransform: 'uppercase', letterSpacing: '0.06em' }}>Selected Product</h4>
              <div style={{ fontSize: '1.25rem', fontWeight: 700, marginBottom: '0.25rem' }}>{selectedProduct.name}</div>
              <div className="badge badge-indigo" style={{ fontSize: '0.75rem' }}>{selectedProduct.id}</div>
            </div>
          )}

          <div className="glass-card-static" style={{ padding: '1.5rem' }}>
            <h4 style={{ fontWeight: 700, marginBottom: '1rem' }}>📋 How It Works</h4>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.875rem' }}>
              {[
                { icon: '➕', title: 'Add Stock', desc: 'Use when restocking from a supplier. Inventory level increases.' },
                { icon: '🛒', title: 'Record Sale', desc: 'Use when units are sold. Inventory level decreases.' },
                { icon: '🔍', title: 'Audit Trail', desc: 'Every operation is logged automatically with timestamp and username.' },
                { icon: '🤖', title: 'AI Retraining', desc: 'New data points improve demand forecasting accuracy.' },
              ].map(item => (
                <div key={item.title} style={{ display: 'flex', gap: '0.75rem' }}>
                  <span style={{ fontSize: '1.25rem', flexShrink: 0 }}>{item.icon}</span>
                  <div>
                    <div style={{ fontWeight: 600, fontSize: '0.875rem', marginBottom: '0.2rem' }}>{item.title}</div>
                    <div style={{ fontSize: '0.78rem', color: 'var(--text-secondary)' }}>{item.desc}</div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
