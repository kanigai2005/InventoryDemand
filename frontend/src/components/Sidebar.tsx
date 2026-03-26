'use client';
import Link from 'next/link';
import { usePathname, useRouter } from 'next/navigation';
import { useAuth } from '@/context/AuthContext';

const NAV_STAFF = [
  { href: '/dashboard/inventory', label: 'Stock Operations', icon: '📦' },
  { href: '/dashboard/history', label: 'Transaction History', icon: '📜' },
];

const NAV_ADMIN = [
  { href: '/dashboard', label: 'Dashboard', icon: '📊' },
  { href: '/dashboard/alerts', label: 'Smart Alerts', icon: '🚨' },
  { href: '/dashboard/bundles', label: 'Bundle Optimizer', icon: '🧩' },
  { href: '/dashboard/pricing', label: 'Dynamic Pricing', icon: '💰' },
  { href: '/dashboard/inventory', label: 'Stock Operations', icon: '📦' },
  { href: '/dashboard/register', label: 'Register Product', icon: '🆕' },
  { href: '/dashboard/users', label: 'Manage Users', icon: '👥' },
  { href: '/dashboard/history', label: 'View History', icon: '📜' },
  { href: '/dashboard/audit', label: 'Audit Log', icon: '🔍' },
];

export default function Sidebar() {
  const { user, logout } = useAuth();
  const pathname = usePathname();
  const router = useRouter();

  const nav = user?.role === 'Admin' ? NAV_ADMIN : NAV_STAFF;

  const handleLogout = () => {
    logout();
    router.replace('/login');
  };

  return (
    <aside className="sidebar">
      {/* Logo */}
      <div style={{ padding: '0.5rem 0.5rem 1.5rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
          <div style={{
            width: 40, height: 40,
            background: 'linear-gradient(135deg, #6366f1, #8b5cf6)',
            borderRadius: 12, display: 'flex', alignItems: 'center', justifyContent: 'center',
            fontSize: '1.25rem', boxShadow: '0 4px 16px rgba(99,102,241,0.35)',
            flexShrink: 0,
          }}>
            🤖
          </div>
          <div>
            <div style={{ fontFamily: "'Outfit', sans-serif", fontWeight: 800, fontSize: '1rem', color: 'var(--text-primary)', lineHeight: 1.2 }}>
              AI Inventory
            </div>
            <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', marginTop: 2 }}>India Edition</div>
          </div>
        </div>
      </div>

      {/* Season Indicator */}
      <div style={{
        padding: '0.625rem 1rem',
        background: 'linear-gradient(135deg, rgba(99,102,241,0.12), rgba(139,92,246,0.08))',
        borderRadius: 10, marginBottom: '1.25rem',
        border: '1px solid rgba(99,102,241,0.2)',
      }}>
        <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: 2 }}>Current Season</div>
        <div style={{ fontSize: '0.85rem', color: '#a5b4fc', fontWeight: 600 }}>
          {new Date().getMonth() >= 2 && new Date().getMonth() <= 5 ? '☀️ Summer' :
           new Date().getMonth() >= 6 && new Date().getMonth() <= 8 ? '🌧️ Monsoon' :
           new Date().getMonth() >= 9 && new Date().getMonth() <= 10 ? '🍂 Post-Monsoon' : '❄️ Winter'}
        </div>
      </div>

      {/* Nav */}
      <nav style={{ flex: 1, overflowY: 'auto' }}>
        {nav.map(item => (
          <Link
            key={item.href}
            href={item.href}
            className={`nav-item ${pathname === item.href ? 'active' : ''}`}
          >
            <span style={{ fontSize: '1.1rem', width: 24, textAlign: 'center' }}>{item.icon}</span>
            <span>{item.label}</span>
          </Link>
        ))}
      </nav>

      {/* User + Logout */}
      <div style={{ borderTop: '1px solid var(--border)', paddingTop: '1rem', marginTop: '1rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', padding: '0.5rem 0.75rem', marginBottom: '0.5rem' }}>
          <div style={{
            width: 34, height: 34, borderRadius: '50%',
            background: 'linear-gradient(135deg, #6366f1, #8b5cf6)',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            fontSize: '0.9rem', fontWeight: 700, color: 'white', flexShrink: 0,
          }}>
            {user?.username?.[0]?.toUpperCase() ?? 'U'}
          </div>
          <div>
            <div style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-primary)' }}>{user?.username}</div>
            <div style={{ fontSize: '0.7rem' }}>
              <span className={`badge ${user?.role === 'Admin' ? 'badge-indigo' : 'badge-low'}`} style={{ padding: '0.1rem 0.5rem', fontSize: '0.65rem' }}>
                {user?.role}
              </span>
            </div>
          </div>
        </div>
        <button id="logout-btn" className="btn-ghost" onClick={handleLogout} style={{ width: '100%', justifyContent: 'center', padding: '0.625rem' }}>
          <span>🚪</span> Sign Out
        </button>
      </div>
    </aside>
  );
}
