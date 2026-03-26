'use client';
import { useEffect, useState } from 'react';
import { getAuditLog } from '@/lib/api';

interface AuditLogEntry {
  username: string;
  action: string;
  resource: string;
  details: string;
  timestamp: string;
}

export default function AuditPage() {
  const [logs, setLogs] = useState<AuditLogEntry[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    getAuditLog(100)
    .then(d => setLogs(d.logs))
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
        <h1 className="page-title">🔍 <span className="gradient-text">Audit Log</span></h1>
        <p className="page-subtitle">Complete ledger of system actions and user operations</p>
      </div>

      <div className="glass-card-static overflow-hidden">
        <table className="data-table">
          <thead>
            <tr>
              <th>Timestamp</th>
              <th>User</th>
              <th>Action</th>
              <th>Resource ID</th>
              <th>Details</th>
            </tr>
          </thead>
          <tbody>
            {[...logs].map((l, idx) => (
              <tr key={idx}>
                <td className="text-gray-400 text-xs">{new Date(l.timestamp).toLocaleString('en-IN')}</td>
                <td className="font-bold text-sky-400">{l.username}</td>
                <td>
                  <span className={`badge ${l.action === 'LOGIN' ? 'badge-indigo' : l.action === 'SALE' ? 'badge-low' : l.action === 'PRODUCT_REGISTERED' ? 'badge-emerald' : 'badge-amber'}`}>
                    {l.action}
                  </span>
                </td>
                <td className="font-mono text-xs">{l.resource || '—'}</td>
                <td className="text-gray-300 italic text-sm">{l.details}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
