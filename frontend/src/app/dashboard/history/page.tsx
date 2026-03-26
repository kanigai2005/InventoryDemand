'use client';
import { useEffect, useState } from 'react';
import { getHistory } from '@/lib/api';

export default function HistoryPage() {
  const [history, setHistory] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    getHistory({ limit: 100 })
      .then(d => setHistory(d.data))
      .catch(e => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return (
    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', minHeight: '60vh' }}>
      <div className="spinner" />
    </div>
  );

  return (
    <div className="animate-fadeIn">
      <div className="page-header">
        <h1 className="page-title">📜 <span className="gradient-text">Transaction History</span></h1>
        <p className="page-subtitle">View all inventory sales and restock activities</p>
      </div>

      <div className="glass-card-static overflow-hidden">
        <table className="data-table">
          <thead>
            <tr>
              <th>Date</th>
              <th>Product ID</th>
              <th>Category</th>
              <th>Region</th>
              <th>Stock</th>
              <th>Units Sold</th>
              <th>Weather</th>
              <th>Price (₹)</th>
            </tr>
          </thead>
          <tbody>
            {[...history].reverse().map((h, idx) => (
              <tr key={idx}>
                <td>{h.Date}</td>
                <td className="font-bold">{h['Product ID']}</td>
                <td><span className="badge badge-indigo">{h.Category}</span></td>
                <td>{h.Region}</td>
                <td className="font-bold">{h['Inventory Level']}</td>
                <td>{h['Units Sold']}</td>
                <td>{h['Weather Condition']}</td>
                <td className="text-green-500 font-bold">₹{h.Price?.toFixed(2)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
