import { useState, useEffect } from 'react';
import { useNavigate, useLocation, Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import type { APIError } from '../types';
import './auth.css';

export default function VerifyEmailPage() {
  const navigate = useNavigate();
  const location = useLocation();
  const { verifyEmail } = useAuth();
  
  // Get email from navigation state
  const email = location.state?.email || '';
  
  const [code, setCode] = useState('');
  const [error, setError] = useState<string>('');
  const [isLoading, setIsLoading] = useState(false);
  const [resendMessage, setResendMessage] = useState<string>('');

  useEffect(() => {
    // Redirect if no email provided
    if (!email) {
      navigate('/signup');
    }
  }, [email, navigate]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');

    if (code.length !== 6) {
      setError('Verification code must be 6 digits');
      return;
    }

    setIsLoading(true);

    try {
      await verifyEmail({ email, code });
      // After successful verification, redirect to login
      navigate('/login', { 
        state: { 
          message: 'Email verified successfully! Please sign in with your credentials.',
          email: email
        } 
      });
    } catch (err) {
      const apiError = err as APIError;
      setError(apiError.message_localized || apiError.message || 'Verification failed');
    } finally {
      setIsLoading(false);
    }
  };

  const handleResendCode = async () => {
    setResendMessage('');
    setError('');
    
    try {
      // TODO: Implement resend code API call
      setResendMessage('Verification code resent! Check your email.');
    } catch (err) {
      const apiError = err as APIError;
      setError(apiError.message_localized || apiError.message || 'Failed to resend code');
    }
  };

  return (
    <div className="verify-email-page">
      <div className="verify-email-container">
        <div className="verify-email-header">
          <h1>CodeSaathi</h1>
          <p>Verify your email</p>
        </div>

        <div className="verify-email-content">
          <div className="success-icon">✓</div>
          <h2>Check your email</h2>
          <p className="verify-message">
            We've sent a verification code to <strong>{email}</strong>
          </p>
          <p className="verify-submessage">
            Enter the 6-digit code below to verify your account.
          </p>

          <form onSubmit={handleSubmit} className="verify-email-form">
            {error && (
              <div className="error-message" role="alert">
                {error}
              </div>
            )}

            {resendMessage && (
              <div className="success-message" role="status">
                {resendMessage}
              </div>
            )}

            <div className="form-group">
              <label htmlFor="code">Verification Code</label>
              <input
                id="code"
                name="code"
                type="text"
                value={code}
                onChange={(e) => setCode(e.target.value.replace(/\D/g, '').slice(0, 6))}
                required
                disabled={isLoading}
                placeholder="000000"
                maxLength={6}
                className="code-input"
                autoComplete="off"
              />
            </div>

            <button type="submit" className="btn btn-primary" disabled={isLoading || code.length !== 6}>
              {isLoading ? 'Verifying...' : 'Verify Email'}
            </button>

            <div className="resend-section">
              <p>Didn't receive the code?</p>
              <button
                type="button"
                onClick={handleResendCode}
                className="btn-link"
                disabled={isLoading}
              >
                Resend code
              </button>
            </div>

            <div className="back-link">
              <Link to="/signup">Back to sign up</Link>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
}
