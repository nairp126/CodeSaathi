import { type ReactNode, useState } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import './Layout.css';

interface LayoutProps {
  children: ReactNode;
}

export default function Layout({ children }: LayoutProps) {
  const navigate = useNavigate();
  const location = useLocation();
  const { user, logout } = useAuth();
  const [isSidebarCollapsed, setIsSidebarCollapsed] = useState(false);

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const toggleSidebar = () => {
    setIsSidebarCollapsed(!isSidebarCollapsed);
  };

  const navItems = [
    { path: '/dashboard', label: 'Dashboard', icon: '🏠' },
    { path: '/explain', label: 'Code Explainer', icon: '📝' },
    { path: '/debug', label: 'Debug Assistant', icon: '🐛' },
    { path: '/query', label: 'Hinglish Query', icon: '💬' },
    { path: '/review', label: 'Code Review', icon: '🔍', isNew: true },
    { path: '/interview', label: 'Interview Prep', icon: '🎯', isNew: true },
    { path: '/learning-path', label: 'Learning Path', icon: '🎓', isNew: true },
  ];

  const isActive = (path: string) => location.pathname === path;

  return (
    <div className="layout">
      <aside className={`layout-sidebar ${isSidebarCollapsed ? 'collapsed' : ''}`}>
        <button 
          className="sidebar-toggle" 
          onClick={toggleSidebar}
          aria-label={isSidebarCollapsed ? 'Expand sidebar' : 'Collapse sidebar'}
        >
          {isSidebarCollapsed ? '→' : '←'}
        </button>

        <div className="sidebar-header">
          <h2 className="sidebar-logo">CodeSaathi</h2>
          <p className="sidebar-tagline">Your AI Coding Companion</p>
        </div>

        <nav className="sidebar-nav">
          {navItems.map((item) => (
            <button
              key={item.path}
              onClick={() => navigate(item.path)}
              className={`nav-item ${isActive(item.path) ? 'active' : ''}`}
            >
              <span className="nav-icon">{item.icon}</span>
              <span className="nav-label">{item.label}</span>
              {item.isNew && <span className="nav-badge">NEW</span>}
            </button>
          ))}
        </nav>

        <div className="sidebar-footer">
          <div className="user-info">
            <div className="user-avatar">
              {user?.name?.charAt(0).toUpperCase() || 'U'}
            </div>
            <div className="user-details">
              <div className="user-name">{user?.name || 'User'}</div>
              <div className="user-email">{user?.email}</div>
            </div>
          </div>
          <button onClick={() => navigate('/profile')} className="btn-profile">
            <span className="btn-icon">⚙️</span>
            <span>Settings</span>
          </button>
          <button onClick={handleLogout} className="btn-logout">
            <span className="btn-icon">🚪</span>
            <span>Logout</span>
          </button>
        </div>
      </aside>

      <main className={`layout-main ${isSidebarCollapsed ? 'expanded' : ''}`}>
        {children}
      </main>
    </div>
  );
}
