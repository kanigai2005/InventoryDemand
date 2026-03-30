'use client';
import Link from 'next/link';
import { usePathname, useRouter } from 'next/navigation';
import { useAuth } from '@/context/AuthContext';

const NAV_STAFF = [
  { href: '/dashboard/inventory', label: 'Stock Operations', icon: '📦' },
];

const NAV_ADMIN = [
  { href: '/dashboard', label: 'Dashboard', icon: '📊' },
  { href: '/dashboard/alerts', label: 'Smart Alerts', icon: '🚨' },
  { href: '/dashboard/bundles', label: 'Bundle Optimizer', icon: '🧩' },
  { href: '/dashboard/pricing', label: 'Dynamic Pricing', icon: '💰' },
  { href: '/dashboard/inventory', label: 'Stock Operations', icon: '📦' },
  { href: '/dashboard/register', label: 'Register Product', icon: '🆕' },
  { href: '/dashboard/users', label: 'Manage Users', icon: '👥' },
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
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.75rem', marginBottom: '1rem' }}>
          <div style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-secondary)' }}>{user?.username}</div>
          <span className="badge badge-low" style={{ fontSize: '0.65rem', padding: '0.1rem 0.4rem' }}>{user?.role}</span>
        </div>
        <button id="logout-btn" className="btn-ghost" onClick={handleLogout} style={{ width: '100%', fontSize: '0.85rem' }}>
          Sign Out
        </button>
      </div>
    </aside>
  );
}
