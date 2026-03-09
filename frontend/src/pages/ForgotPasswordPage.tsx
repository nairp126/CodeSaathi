import { useState } from 'react';
import { Link } from 'react-router-dom';
import './auth.css';

export default function ForgotPasswordPage() {
  const [email, setEmail] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string>('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('Password reset feature is not yet implemented. Please contact support for assistance.');
    setIsLoading(false);
    
    // TODO: Implement password reset when backend endpoints are ready
    // try {
    //   await authService.requestPasswordReset(email);
    //   setSuccess(true);
    // } catch (err) {
    //   const apiError = err as APIError;
    //   setError(apiError.message_localized || apiError.message || 'Failed to send reset email');
    // } finally {
    //   setIsLoading(false);
    // }
  };

  return (
    <div className="forgot-password-page">
      <div className="forgot-password-container">
        <div className="forgot-password-header">
          <h1>Reset Password</h1>
          <p>Enter your email to receive a password reset link</p>
        </div>

        <form onSubmit={handleSubmit} className="forgot-password-form">
          {error && (
            <div className="error-message" role="alert">
              {error}
              </div>
            )}

            <div className="form-group">
              <label htmlFor="email">Email Address</label>
              <input
                id="email"
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
                disabled={isLoading}
                placeholder="your@email.com"
              />
            </div>

            <button type="submit" className="btn btn-primary" disabled={isLoading}>
              {isLoading ? 'Sending...' : 'Send Reset Link'}
            </button>

            <div className="back-to-login">
              <Link to="/login">Back to Login</Link>
            </div>
          </form>
      </div>
    </div>
  );
}
