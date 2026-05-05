// src/components/Layout.jsx
import React from 'react';
import { Outlet, Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import './Layout.css';

function Layout() {
  const { user, logout, isAdmin } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="layout-container">
      <aside className="layout-sidebar">
        <div className="sidebar-header">
          <h2>Meridian BRM</h2>
          <p>Platform</p>
        </div>
        <nav className="sidebar-nav">
          <Link to="/dashboard" className="nav-link">📊 Dashboard</Link>
          <Link to="/customers" className="nav-link">👥 Customers</Link>
          <Link to="/affiliations" className="nav-link">🤝 Affiliations</Link>
          <Link to="/notes" className="nav-link">📝 Notes</Link>
          {isAdmin && (
            <Link to="/admin/users" className="nav-link">👑 Admin Panel</Link>
          )}
        </nav>
        <div className="sidebar-footer">
          <div className="user-info">
            <div className="user-name">{user?.full_name || user?.username}</div>
            <div className="user-role">{user?.role}</div>
          </div>
          <button onClick={handleLogout} className="logout-button">🚪 Logout</button>
        </div>
      </aside>
      <main className="layout-main">
        <div className="main-content">
          <Outlet />
        </div>
      </main>
    </div>
  );
}

export default Layout;
