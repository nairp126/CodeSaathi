import { Link } from 'react-router-dom';
import './HomePage.css';

export default function HomePage() {
  return (
    <div className="home-page">
      <nav className="navbar">
        <div className="nav-container">
          <div className="nav-brand">
            <h1>CodeSaathi</h1>
          </div>
          <div className="nav-links">
            <Link to="/login" className="nav-link">Login</Link>
            <Link to="/signup" className="nav-link btn-primary">Sign Up</Link>
          </div>
        </div>
      </nav>

      <main className="hero-section">
        <div className="hero-content">
          <h1 className="hero-title">
            Learn to Code in <span className="highlight">Your Language</span>
          </h1>
          <p className="hero-subtitle">
            CodeSaathi helps you understand programming concepts in Hindi, Tamil, Telugu, Bengali, Marathi, and Gujarati
          </p>
          <div className="hero-actions">
            <Link to="/login" className="btn btn-large btn-primary">
              Get Started
            </Link>
            <Link to="/signup" className="btn btn-large btn-secondary">
              Create Account
            </Link>
          </div>
        </div>

        <div className="features-grid">
          <div className="feature-card">
            <div className="feature-icon">💡</div>
            <h3>Code Explanation</h3>
            <p>Get code explained in your native language with examples</p>
          </div>

          <div className="feature-card">
            <div className="feature-icon">🐛</div>
            <h3>Debug Assistant</h3>
            <p>Understand errors and get solutions in your language</p>
          </div>

          <div className="feature-card">
            <div className="feature-icon">🗣️</div>
            <h3>Hinglish Queries</h3>
            <p>Ask coding questions in Hinglish and get answers</p>
          </div>

          <div className="feature-card">
            <div className="feature-icon">🎯</div>
            <h3>Interactive Learning</h3>
            <p>Practice coding with real-time feedback</p>
          </div>
        </div>
      </main>

      <section className="languages-section">
        <h2>Supported Languages</h2>
        <div className="languages-grid">
          <div className="language-badge">🇮🇳 Hindi</div>
          <div className="language-badge">🇮🇳 Tamil</div>
          <div className="language-badge">🇮🇳 Telugu</div>
          <div className="language-badge">🇮🇳 Bengali</div>
          <div className="language-badge">🇮🇳 Marathi</div>
          <div className="language-badge">🇮🇳 Gujarati</div>
        </div>
      </section>

      <footer className="footer">
        <div className="footer-content">
          <p>&copy; 2026 CodeSaathi Platform. Making coding accessible to everyone.</p>
        </div>
      </footer>
    </div>
  );
}
