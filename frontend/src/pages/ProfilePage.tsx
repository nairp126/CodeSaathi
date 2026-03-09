import { useState } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { useToast } from '../hooks/useToast';
import './ProfilePage.css';

export default function ProfilePage() {
  const { user } = useAuth();
  const toast = useToast();

  // Profile state
  const [name, setName] = useState(user?.name || '');
  const [skillLevel, setSkillLevel] = useState(user?.skill_level || 'beginner');
  const [preferredLanguage, setPreferredLanguage] = useState(user?.preferred_language || 'en');
  const [isEditingProfile, setIsEditingProfile] = useState(false);
  const [isSavingProfile, setIsSavingProfile] = useState(false);

  // Password state
  const [currentPassword, setCurrentPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [isChangingPassword, setIsChangingPassword] = useState(false);

  const handleSaveProfile = async () => {
    setIsSavingProfile(true);
    try {
      // TODO: Implement API call to update profile
      await new Promise(resolve => setTimeout(resolve, 1000)); // Simulate API call
      toast.success('Profile updated successfully!');
      setIsEditingProfile(false);
    } catch (error) {
      toast.error('Failed to update profile. Please try again.');
    } finally {
      setIsSavingProfile(false);
    }
  };

  const handleChangePassword = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (newPassword !== confirmPassword) {
      toast.error('New passwords do not match!');
      return;
    }

    if (newPassword.length < 8) {
      toast.error('Password must be at least 8 characters long!');
      return;
    }

    setIsChangingPassword(true);
    try {
      // TODO: Implement API call to change password
      await new Promise(resolve => setTimeout(resolve, 1000)); // Simulate API call
      toast.success('Password changed successfully!');
      setCurrentPassword('');
      setNewPassword('');
      setConfirmPassword('');
    } catch (error) {
      toast.error('Failed to change password. Please try again.');
    } finally {
      setIsChangingPassword(false);
    }
  };

  const handleCancelEdit = () => {
    setName(user?.name || '');
    setSkillLevel(user?.skill_level || 'beginner');
    setPreferredLanguage(user?.preferred_language || 'en');
    setIsEditingProfile(false);
  };

  return (
    <div className="profile-page">
      <toast.ToastContainer />
      
      <div className="profile-header">
        <h1>Profile & Settings</h1>
        <p>Manage your account settings and preferences</p>
      </div>

      <div className="profile-container">
        {/* Profile Information Card */}
        <div className="profile-card">
          <div className="card-header">
            <h2>Profile Information</h2>
            {!isEditingProfile && (
              <button 
                onClick={() => setIsEditingProfile(true)} 
                className="btn btn-secondary btn-small"
              >
                ✏️ Edit
              </button>
            )}
          </div>

          <div className="profile-form">
            <div className="form-group">
              <label htmlFor="name">Full Name</label>
              <input
                id="name"
                type="text"
                value={name}
                onChange={(e) => setName(e.target.value)}
                disabled={!isEditingProfile}
                className="form-input"
              />
            </div>

            <div className="form-group">
              <label htmlFor="email">Email Address</label>
              <input
                id="email"
                type="email"
                value={user?.email || ''}
                disabled
                className="form-input"
              />
              <small className="form-hint">Email cannot be changed</small>
            </div>

            <div className="form-group">
              <label htmlFor="skill-level">Skill Level</label>
              <select
                id="skill-level"
                value={skillLevel}
                onChange={(e) => setSkillLevel(e.target.value as 'beginner' | 'intermediate' | 'advanced')}
                disabled={!isEditingProfile}
                className="form-select"
              >
                <option value="beginner">Beginner</option>
                <option value="intermediate">Intermediate</option>
                <option value="advanced">Advanced</option>
              </select>
            </div>

            <div className="form-group">
              <label htmlFor="preferred-language">Preferred Language</label>
              <select
                id="preferred-language"
                value={preferredLanguage}
                onChange={(e) => setPreferredLanguage(e.target.value)}
                disabled={!isEditingProfile}
                className="form-select"
              >
                <option value="en">English</option>
                <option value="hi">हिंदी (Hindi)</option>
                <option value="ta">தமிழ் (Tamil)</option>
                <option value="te">తెలుగు (Telugu)</option>
                <option value="bn">বাংলা (Bengali)</option>
                <option value="mr">मराठी (Marathi)</option>
                <option value="gu">ગુજરાતી (Gujarati)</option>
              </select>
            </div>

            <div className="form-group">
              <label>Subscription Tier</label>
              <div className="subscription-badge">
                {user?.subscription_tier || 'Free'}
              </div>
            </div>

            {isEditingProfile && (
              <div className="form-actions">
                <button
                  onClick={handleSaveProfile}
                  disabled={isSavingProfile}
                  className="btn btn-primary"
                >
                  {isSavingProfile ? (
                    <>
                      <span className="spinner-small"></span>
                      Saving...
                    </>
                  ) : (
                    'Save Changes'
                  )}
                </button>
                <button
                  onClick={handleCancelEdit}
                  disabled={isSavingProfile}
                  className="btn btn-secondary"
                >
                  Cancel
                </button>
              </div>
            )}
          </div>
        </div>

        {/* Change Password Card */}
        <div className="profile-card">
          <div className="card-header">
            <h2>Change Password</h2>
          </div>

          <form onSubmit={handleChangePassword} className="profile-form">
            <div className="form-group">
              <label htmlFor="current-password">Current Password</label>
              <input
                id="current-password"
                type="password"
                value={currentPassword}
                onChange={(e) => setCurrentPassword(e.target.value)}
                required
                className="form-input"
                placeholder="Enter current password"
              />
            </div>

            <div className="form-group">
              <label htmlFor="new-password">New Password</label>
              <input
                id="new-password"
                type="password"
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
                required
                minLength={8}
                className="form-input"
                placeholder="Enter new password"
              />
              <small className="form-hint">Must be at least 8 characters</small>
            </div>

            <div className="form-group">
              <label htmlFor="confirm-password">Confirm New Password</label>
              <input
                id="confirm-password"
                type="password"
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                required
                minLength={8}
                className="form-input"
                placeholder="Confirm new password"
              />
            </div>

            <div className="form-actions">
              <button
                type="submit"
                disabled={isChangingPassword}
                className="btn btn-primary"
              >
                {isChangingPassword ? (
                  <>
                    <span className="spinner-small"></span>
                    Changing...
                  </>
                ) : (
                  'Change Password'
                )}
              </button>
            </div>
          </form>
        </div>

        {/* Account Information Card */}
        <div className="profile-card">
          <div className="card-header">
            <h2>Account Information</h2>
          </div>

          <div className="info-grid">
            <div className="info-item">
              <span className="info-label">User ID:</span>
              <span className="info-value">{user?.user_id}</span>
            </div>
            <div className="info-item">
              <span className="info-label">Account Status:</span>
              <span className="status-badge active">Active</span>
            </div>
            <div className="info-item">
              <span className="info-label">Member Since:</span>
              <span className="info-value">
                {user?.created_at ? new Date(user.created_at).toLocaleDateString() : 'N/A'}
              </span>
            </div>
          </div>
        </div>

        {/* API Key Card for Chrome Extension */}
        <div className="profile-card">
          <div className="card-header">
            <h2>Chrome Extension API Key</h2>
          </div>

          <div className="api-key-section">
            <p className="api-key-description">
              Use this token to authenticate the CodeSaathi Chrome Extension for translating documentation.
            </p>

            <div className="api-key-box">
              <label htmlFor="api-key-display">Your API Key (JWT Token):</label>
              <div className="api-key-display-wrapper">
                <input
                  id="api-key-display"
                  type="text"
                  value={localStorage.getItem('id_token') || 'Not available'}
                  readOnly
                  className="api-key-input"
                />
                <button
                  onClick={() => {
                    const token = localStorage.getItem('id_token');
                    if (token) {
                      navigator.clipboard.writeText(token);
                      toast.success('API key copied to clipboard!');
                    } else {
                      toast.error('No API key available. Please log in again.');
                    }
                  }}
                  className="btn btn-secondary btn-copy"
                >
                  📋 Copy
                </button>
              </div>
              <small className="form-hint">
                This is your authentication token. Copy it and paste it in the Chrome Extension settings.
              </small>
            </div>

            <div className="api-key-instructions">
              <h3>How to use with Chrome Extension:</h3>
              <ol>
                <li>Click the "Copy" button above to copy your API key</li>
                <li>Open the CodeSaathi Chrome Extension</li>
                <li>Click "Settings" in the extension popup</li>
                <li>Paste the API key in the "API Key" field</li>
                <li>Click "Save Settings"</li>
                <li>You can now translate documentation pages!</li>
              </ol>
              
              <div className="api-key-note">
                <strong>Note:</strong> This token expires when you log out. If the extension stops working, 
                come back here and copy a fresh token.
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
