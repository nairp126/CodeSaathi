import { useAuth } from '../contexts/AuthContext';
import { useNavigate } from 'react-router-dom';
import { useEffect, useState } from 'react';
import { historyService, type QueryHistoryItem } from '../services/historyService';
import { useToast } from '../hooks/useToast';
import './DashboardPage.css';

export default function DashboardPage() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const toast = useToast();
  const [queryHistory, setQueryHistory] = useState<QueryHistoryItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    // Only fetch if user is authenticated
    if (user) {
      fetchQueryHistory();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [user]);

  const fetchQueryHistory = async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await historyService.getQueryHistory(10);
      setQueryHistory(response.queries || []);
    } catch (err: any) {
      console.error('Failed to fetch query history:', err);
      // Don't show error for empty history, just show empty state
      setQueryHistory([]);
      setError(null);
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = () => {
    logout();
    toast.success('Logged out successfully!');
    navigate('/login');
  };

  const formatTimestamp = (timestamp: string) => {
    const date = new Date(timestamp);
    return date.toLocaleString();
  };

  const getQueryTypeLabel = (type: string) => {
    switch (type) {
      case 'code_explanation':
        return '📝 Code Explanation';
      case 'debug_assistant':
        return '🐛 Debug Assistant';
      case 'hinglish_query':
        return '💬 Hinglish Query';
      default:
        return type;
    }
  };

  return (
    <div className="dashboard-page">
      <toast.ToastContainer />
      <div className="dashboard-header">
        <h1>Dashboard</h1>
        <button onClick={handleLogout} className="btn btn-secondary logout-btn">
          Logout
        </button>
      </div>

      <div className="dashboard-grid">
        <div className="dashboard-card">
          <h2>Profile</h2>
          <div className="profile-info">
            <div className="info-item">
              <span className="info-label">Name:</span>
              <span className="info-value">{user?.name}</span>
            </div>
            <div className="info-item">
              <span className="info-label">Email:</span>
              <span className="info-value">{user?.email}</span>
            </div>
            <div className="info-item">
              <span className="info-label">Skill Level:</span>
              <span className="info-value">{user?.skill_level}</span>
            </div>
            <div className="info-item">
              <span className="info-label">Preferred Language:</span>
              <span className="info-value">{user?.preferred_language}</span>
            </div>
            <div className="info-item">
              <span className="info-label">Subscription:</span>
              <span className="info-value">{user?.subscription_tier}</span>
            </div>
          </div>
        </div>

        <div className="dashboard-card">
          <h2>Quick Actions</h2>
          <div className="actions-grid">
            <button
              onClick={() => navigate('/explain')}
              className="action-btn"
            >
              <span className="action-icon">📝</span>
              <span className="action-label">Explain Code</span>
            </button>
            <button
              onClick={() => navigate('/debug')}
              className="action-btn"
            >
              <span className="action-icon">🐛</span>
              <span className="action-label">Debug Assistant</span>
            </button>
            <button
              onClick={() => navigate('/query')}
              className="action-btn"
            >
              <span className="action-icon">💬</span>
              <span className="action-label">Hinglish Query</span>
            </button>
            <button
              onClick={() => navigate('/review')}
              className="action-btn action-btn-new"
            >
              <span className="action-icon">🔍</span>
              <span className="action-label">Code Review</span>
              <span className="new-badge">NEW</span>
            </button>
            <button
              onClick={() => navigate('/interview')}
              className="action-btn action-btn-new"
            >
              <span className="action-icon">🎯</span>
              <span className="action-label">Interview Prep</span>
              <span className="new-badge">NEW</span>
            </button>
            <button
              onClick={() => navigate('/learning-path')}
              className="action-btn action-btn-new"
            >
              <span className="action-icon">🎓</span>
              <span className="action-label">Learning Path</span>
              <span className="new-badge">NEW</span>
            </button>
          </div>
        </div>

        <div className="dashboard-card">
          <h2>Query History</h2>
          {loading ? (
            <div className="loading-skeleton-container">
              {[1, 2, 3].map((i) => (
                <div key={i} className="loading-skeleton skeleton-text" style={{ marginBottom: '1rem' }} />
              ))}
            </div>
          ) : error ? (
            <div className="empty-state">
              <div className="empty-state-icon">⚠️</div>
              <p style={{ color: '#e74c3c' }}>{error}</p>
            </div>
          ) : queryHistory.length === 0 ? (
            <div className="empty-state">
              <div className="empty-state-icon">📝</div>
              <p>No query history yet. Start using CodeSaathi to see your history here.</p>
            </div>
          ) : (
            <div className="history-list">
              {queryHistory.map((item) => (
                <div key={item.query_id} className="history-item">
                  <div className="history-header">
                    <span className="history-type">{getQueryTypeLabel(item.query_type)}</span>
                    <span className="history-time">{formatTimestamp(item.timestamp)}</span>
                  </div>
                  <div className="history-query">{item.query_text}</div>
                  {item.code_snippet && (
                    <div className="history-code">{item.code_snippet.substring(0, 100)}...</div>
                  )}
                  <div className="history-meta">
                    <span>Language: {item.language}</span>
                    {item.model_used && <span>Model: {item.model_used}</span>}
                    {item.cached && <span className="cached-badge">Cached</span>}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="dashboard-card">
          <h2>Learning Progress</h2>
          <div className="empty-state">
            <div className="empty-state-icon">🎓</div>
            <p>Start your personalized learning journey!</p>
            <button
              onClick={() => navigate('/learning-path')}
              className="btn btn-primary"
              style={{ marginTop: '1rem' }}
            >
              Create Learning Path
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
