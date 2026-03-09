import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import './PageHeader.css';

interface PageHeaderProps {
  title: string;
  subtitle?: string;
}

export default function PageHeader({ title, subtitle }: PageHeaderProps) {
  const navigate = useNavigate();
  const { logout } = useAuth();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="page-header-nav">
      <button 
        onClick={() => navigate('/dashboard')} 
        className="back-btn"
        aria-label="Back to Dashboard"
      >
        ← Dashboard
      </button>
      <div className="page-title-section">
        <h1>{title}</h1>
        {subtitle && <p>{subtitle}</p>}
      </div>
      <button 
        onClick={handleLogout} 
        className="logout-btn-header"
        aria-label="Logout"
      >
        Logout
      </button>
    </div>
  );
}
