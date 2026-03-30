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

  return (
    <div className="animate-fadeIn" style={{ maxWidth: 600, margin: '0 auto' }}>
      <div className="page-header" style={{ textAlign: 'center', marginBottom: '2.5rem' }}>
        <h1 className="page-title" style={{ fontSize: '1.75rem', marginBottom: '0.4rem' }}>
           Stock Operations
        </h1>
        <p className="page-subtitle">Update inventory levels and record sales</p>
      </div>

      <div className="glass-card-static" style={{ padding: '2rem' }}>
        {success && <div className="alert-banner success" style={{ marginBottom: '1.5rem' }}><span>✅</span><span>{success}</span></div>}
        {error && <div className="alert-banner error" style={{ marginBottom: '1.5rem' }}><span>⚠️</span><span>{error}</span></div>}

        <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          <div>
            <label style={{ display: 'block', fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '0.5rem' }}>Product</label>
            <select className="select-field" value={selectedId} onChange={e => setSelectedId(e.target.value)} disabled={prodLoading}>
              {products.map(p => <option key={p.id} value={p.id}>{p.name} ({p.id})</option>)}
            </select>
          </div>

          <div>
            <label style={{ display: 'block', fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '0.5rem' }}>Operation</label>
            <div style={{ display: 'flex', gap: '0.5rem', background: 'rgba(255,255,255,0.05)', padding: '0.3rem', borderRadius: 10 }}>
              <button
                type="button"
                className={operation === 'add' ? 'btn-primary' : 'btn-ghost'}
                onClick={() => setOperation('add')}
                style={{ flex: 1, padding: '0.6rem', fontSize: '0.85rem', background: operation === 'add' ? '' : 'transparent', border: 'none' }}
              >
                Add Stock
              </button>
              <button
                type="button"
                className={operation === 'sale' ? 'btn-primary' : 'btn-ghost'}
                onClick={() => setOperation('sale')}
                style={{ flex: 1, padding: '0.6rem', fontSize: '0.85rem', background: operation === 'sale' ? '' : 'transparent', border: 'none' }}
              >
                Record Sale
              </button>
            </div>
          </div>

          <div>
            <label style={{ display: 'block', fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '0.5rem' }}>Quantity</label>
            <input
              type="number"
              className="input-field"
              value={quantity}
              min={1}
              onChange={e => setQuantity(Number(e.target.value))}
              required
            />
          </div>

          <button type="submit" className="btn-primary" disabled={loading} style={{ justifyContent: 'center', padding: '0.875rem', marginTop: '0.5rem' }}>
            {loading ? <span className="spinner" style={{ width: 18, height: 18 }} /> : (operation === 'add' ? 'Update Stock' : 'Confirm Sale')}
          </button>
        </form>
      </div>
      
      <p style={{ textAlign: 'center', marginTop: '2rem', fontSize: '0.75rem', color: 'var(--text-muted)' }}>
        All operations are logged for auditing purposes.
      </p>
    </div>
  );
}
