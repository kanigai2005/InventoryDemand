'use client';
import { useEffect, useState, FormEvent } from 'react';
import { getUsers, createUser, deleteUser } from '@/lib/api';
import { useAuth } from '@/context/AuthContext';

interface UserData { username: string; role: string; created_at: string; last_login: string; }

export default function UsersPage() {
  const { user } = useAuth();
  const [users, setUsers] = useState<UserData[]>([]);
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [role, setRole] = useState('Staff');
  const [loading, setLoading] = useState(true);
  const [btnLoading, setBtnLoading] = useState(false);
  const [success, setSuccess] = useState('');
  const [error, setError] = useState('');

  const fetchUsers = () => {
    getUsers()
      .then(d => setUsers(d.users))
      .catch(e => setError(e.message))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    fetchUsers();
  }, []);

  const handleCreate = async (e: FormEvent) => {
    e.preventDefault();
    setBtnLoading(true); setSuccess(''); setError('');
    try {
      const res = await createUser({ username, password, role });
      setSuccess(res.message);
      setUsername(''); setPassword('');
      fetchUsers();
    } catch (err: any) {
      setError(err.message || 'Error creating user');
    } finally {
      setBtnLoading(false);
    }
  };

  const handleDelete = async (u: string) => {
    if (u === user?.username) return alert('You cannot delete yourself!');
    if (!confirm(`Are you sure you want to delete user "${u}"?`)) return;
    try {
      await deleteUser(u);
      fetchUsers();
    } catch (err: any) {
      alert(err.message || 'Error deleting user');
    }
  };

  if (loading) return (
    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', minHeight: '60vh' }}>
      <div className="spinner" />
    </div>
  );

  return (
    <div className="animate-fadeIn">
      <div className="page-header">
        <h1 className="page-title">👥 <span className="gradient-text">Manage Users</span></h1>
        <p className="page-subtitle">Admin-only control of system accounts and roles</p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem', alignItems: 'start' }}>
        <div className="glass-card-static" style={{ padding: '2rem' }}>
          <h3 className="font-bold text-lg mb-4">➕ Add New User</h3>
          <form onSubmit={handleCreate} className="space-y-4">
            <input
              type="text"
              className="input-field"
              placeholder="Username"
              value={username}
              onChange={e => setUsername(e.target.value)}
              required
            />
            <input
              type="password"
              className="input-field"
              placeholder="Password"
              value={password}
              onChange={e => setPassword(e.target.value)}
              required
            />
            <select className="select-field" value={role} onChange={e => setRole(e.target.value)}>
              <option value="Staff">Staff</option>
              <option value="Admin">Admin</option>
            </select>
            <button type="submit" className="btn-primary" disabled={btnLoading} style={{ width: '100%', justifyContent: 'center' }}>
              {btnLoading ? <div className="spinner" style={{ width: 14, height: 14 }} /> : '+ Create Account'}
            </button>
          </form>
          {success && <div className="alert-banner success" style={{ marginTop: '1rem' }}>{success}</div>}
          {error && <div className="alert-banner error" style={{ marginTop: '1rem' }}>{error}</div>}
        </div>

        <div className="glass-card-static overflow-hidden">
          <table className="data-table">
            <thead>
              <tr>
                <th>Username</th>
                <th>Role</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {users.map(u => (
                <tr key={u.username}>
                  <td className="font-bold">{u.username}</td>
                  <td>
                    <span className={`badge ${u.role === 'Admin' ? 'badge-indigo' : 'badge-low'}`}>
                      {u.role}
                    </span>
                  </td>
                  <td>
                    <button
                      className="text-red-500 hover:text-red-400 p-2"
                      onClick={() => handleDelete(u.username)}
                      disabled={u.username === user?.username}
                    >
                      🗑️
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
