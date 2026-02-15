import React from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import { clearDatabase } from '../api/client';

function Layout({ children }) {
  const navigate = useNavigate();

  const handleClearData = async () => {
    if (window.confirm('Are you sure you want to clear all data? This cannot be undone.')) {
      try {
        await clearDatabase();
        alert('Database cleared successfully.');
        navigate('/upload');
        window.location.reload(); // Refresh to clear any cached states
      } catch (error) {
        console.error('Error clearing database:', error);
        alert('Failed to clear database.');
      }
    }
  };

  return (
    <div className="app-layout">
      <aside className="sidebar">
        <div className="sidebar-header">
          <div className="sidebar-logo">
            <div className="sidebar-logo-icon">📊</div>
            <span className="sidebar-logo-text">FinVista</span>
          </div>
        </div>
        <nav className="sidebar-nav">
          <NavLink to="/" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`} end>
            <span className="nav-icon">🏠</span>
            Dashboard
          </NavLink>
          <NavLink to="/upload" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
            <span className="nav-icon">📄</span>
            Upload Statement
          </NavLink>
          <NavLink to="/model" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
            <span className="nav-icon">📈</span>
            Financial Model
          </NavLink>
          
          <button 
            onClick={handleClearData} 
            className="nav-link clear-data-btn"
            style={{ 
              marginTop: 'auto', 
              background: 'none', 
              border: 'none', 
              color: '#ff4d4d', 
              cursor: 'pointer',
              textAlign: 'left',
              width: '100%',
              padding: '12px 16px',
              fontSize: 'inherit',
              fontFamily: 'inherit'
            }}
          >
            <span className="nav-icon">🗑️</span>
            Clear All Data
          </button>
        </nav>
        <div className="sidebar-footer">
          FinVista v1.0 — Local Dashboard
        </div>
      </aside>
      <main className="main-content">
        {children}
      </main>
    </div>
  );
}

export default Layout;
