'use client';
import { useState, FormEvent } from 'react';
import { useRouter } from 'next/navigation';
import { registerProduct } from '@/lib/api';
import { useAuth } from '@/context/AuthContext';

export default function RegisterPage() {
  const { user } = useAuth();
  const router = useRouter();
  const [name, setName] = useState('');
  const [category, setCategory] = useState('Groceries');
  const [region, setRegion] = useState('North');
  const [stock, setStock] = useState(0);
  const [price, setPrice] = useState(0);
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState('');
  const [error, setError] = useState('');

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setLoading(true); setSuccess(''); setError('');
    try {
      const res = await registerProduct({
        name, category, region, stock, price,
        username: user?.username ?? 'system'
      });
      setSuccess(res.message);
      // Reset form
      setName(''); setStock(0); setPrice(0);
    } catch (err: any) {
      setError(err.message || 'Registration failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="animate-fadeIn">
      <div className="page-header">
        <h1 className="page-title">🆕 <span className="gradient-text">Register New Product</span></h1>
        <p className="page-subtitle">Add a new item to the global inventory registry</p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem', alignItems: 'start' }}>
        <div className="glass-card-static" style={{ padding: '2rem' }}>
          {success && <div className="alert-banner success" style={{ marginBottom: '1.25rem' }}><span>✅</span><span>{success}</span></div>}
          {error && <div className="alert-banner error" style={{ marginBottom: '1.25rem' }}><span>⚠️</span><span>{error}</span></div>}

          <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr', gap: '1rem' }}>
              <div>
                <label className="block text-xs font-bold text-gray-400 uppercase tracking-widest mb-1.5 px-1">Product Name</label>
                <input
                  type="text"
                  className="input-field"
                  placeholder="e.g. Organic Basmati Rice"
                  value={name}
                  onChange={e => setName(e.target.value)}
                  required
                />
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                <div>
                  <label className="block text-xs font-bold text-gray-400 uppercase tracking-widest mb-1.5 px-1">Category</label>
                  <select className="select-field" value={category} onChange={e => setCategory(e.target.value)}>
                    <option value="Groceries">Groceries</option>
                    <option value="Electronics">Electronics</option>
                    <option value="Toys">Toys</option>
                    <option value="Clothing">Clothing</option>
                    <option value="Home">Home</option>
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-bold text-gray-400 uppercase tracking-widest mb-1.5 px-1">Region</label>
                  <select className="select-field" value={region} onChange={e => setRegion(e.target.value)}>
                    <option value="North">North</option>
                    <option value="South">South</option>
                    <option value="East">East</option>
                    <option value="West">West</option>
                    <option value="Central">Central</option>
                  </select>
                </div>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                <div>
                  <label className="block text-xs font-bold text-gray-400 uppercase tracking-widest mb-1.5 px-1">Initial Stock</label>
                  <input
                    type="number"
                    className="input-field"
                    value={stock}
                    onChange={e => setStock(Number(e.target.value))}
                    min={0}
                    required
                  />
                </div>
                <div>
                  <label className="block text-xs font-bold text-gray-400 uppercase tracking-widest mb-1.5 px-1">Base Price (₹)</label>
                  <input
                    type="number"
                    className="input-field"
                    value={price}
                    onChange={e => setPrice(Number(e.target.value))}
                    min={0}
                    step={0.01}
                    required
                  />
                </div>
              </div>
            </div>

            <button type="submit" className="btn-primary" disabled={loading} style={{ justifyContent: 'center', padding: '0.875rem' }}>
              {loading ? (
                <><div className="spinner" style={{ width: 16, height: 16, borderWidth: 2 }} /> Registering…</>
              ) : (
                <><span>✨</span> Complete Registration</>
              )}
            </button>
          </form>
        </div>

        <div className="glass-card-static" style={{ padding: '2rem' }}>
          <h3 className="font-bold text-lg mb-4">📘 Registration Guide</h3>
          <div className="space-y-4">
            <div className="flex gap-3">
              <span className="text-xl">🆔</span>
              <div>
                <strong className="block text-sm">Auto-ID Generation</strong>
                <p className="text-xs text-gray-400">The system automatically assigns a unique Product ID (e.g., P103) based on the next available serial number.</p>
              </div>
            </div>
            <div className="flex gap-3">
              <span className="text-xl">🗺️</span>
              <div>
                <strong className="block text-sm">Regional Scoping</strong>
                <p className="text-xs text-gray-400">Products are scoped to specific Indian regions to track localized demand patterns and seasonal climate impacts.</p>
              </div>
            </div>
            <div className="flex gap-3">
              <span className="text-xl">📊</span>
              <div>
                <strong className="block text-sm">ML Initialization</strong>
                <p className="text-xs text-gray-400">Once registered, the AI starts monitoring current stock. After 7 days of sales, demand forecasting will activate.</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
