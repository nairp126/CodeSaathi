import { apiClient, apiService } from './api';
import type { AuthResponse, LoginCredentials, SignupData, SignupResponse, VerifyEmailData, User } from '../types';

export const authService = {
  async login(credentials: LoginCredentials): Promise<AuthResponse> {
    try {
      const response = await apiClient.post<{ data: AuthResponse }>('/auth/signin', {
        operation: 'signin',
        auth_method: 'email',
        credentials: {
          email: credentials.email,
          password: credentials.password
        }
      });
      return response.data.data;
    } catch (error) {
      throw apiService.handleError(error);
    }
  },

  async signup(data: SignupData): Promise<SignupResponse> {
    try {
      const response = await apiClient.post<{ data: SignupResponse }>('/auth/signup', {
        operation: 'signup',
        email: data.email,
        password: data.password,
        name: data.name,
        preferred_language: data.preferred_language
      });
      return response.data.data;
    } catch (error) {
      throw apiService.handleError(error);
    }
  },

  async verifyEmail(data: VerifyEmailData): Promise<void> {
    try {
      await apiClient.post('/auth/verify', {
        operation: 'verify',
        email: data.email,
        code: data.code
      });
      // Verification successful, no auth response returned
    } catch (error) {
      throw apiService.handleError(error);
    }
  },

  async loginWithGoogle(token: string): Promise<AuthResponse> {
    try {
      const response = await apiClient.post<{ data: AuthResponse }>('/auth/signin', {
        operation: 'signin',
        auth_method: 'google',
        credentials: {
          id_token: token
        }
      });
      return response.data.data;
    } catch (error) {
      throw apiService.handleError(error);
    }
  },

  async createGuestSession(): Promise<AuthResponse> {
    try {
      const response = await apiClient.post<{ data: AuthResponse }>('/auth/guest', {
        operation: 'guest'
      });
      return response.data.data;
    } catch (error) {
      throw apiService.handleError(error);
    }
  },

  async validateToken(): Promise<User> {
    try {
      const token = this.getStoredToken();
      const response = await apiClient.post<{ data: User }>('/auth/validate', {
        operation: 'validate',
        token: token
      });
      return response.data.data;
    } catch (error) {
      throw apiService.handleError(error);
    }
  },

  async requestPasswordReset(email: string): Promise<void> {
    try {
      await apiClient.post('/auth/reset-password', { email });
    } catch (error) {
      throw apiService.handleError(error);
    }
  },

  async resetPassword(token: string, newPassword: string): Promise<void> {
    try {
      await apiClient.post('/auth/reset-password/confirm', { token, new_password: newPassword });
    } catch (error) {
      throw apiService.handleError(error);
    }
  },

  logout(): void {
    localStorage.removeItem('access_token');
    localStorage.removeItem('id_token');
    localStorage.removeItem('refresh_token');
    localStorage.removeItem('user');
  },

  saveAuthData(authResponse: AuthResponse): void {
    localStorage.setItem('access_token', authResponse.access_token);
    localStorage.setItem('id_token', authResponse.id_token);
    if (authResponse.refresh_token) {
      localStorage.setItem('refresh_token', authResponse.refresh_token);
    }
    
    // Decode JWT to get user info
    let userName = '';
    try {
      const payload = JSON.parse(atob(authResponse.id_token.split('.')[1]));
      userName = payload.name || payload['cognito:username'] || payload.email || '';
    } catch (e) {
      console.error('Failed to decode JWT:', e);
    }
    
    // Create user object from auth response
    const user: User = {
      user_id: authResponse.user_id,
      email: authResponse.email,
      name: userName,
      preferred_language: 'en',
      skill_level: 'beginner',
      subscription_tier: authResponse.role === 'pro' ? 'pro' : 'free',
      created_at: new Date().toISOString(),
      last_active: new Date().toISOString()
    };
    localStorage.setItem('user', JSON.stringify(user));
  },

  getStoredUser(): User | null {
    const userStr = localStorage.getItem('user');
    if (!userStr) return null;
    try {
      return JSON.parse(userStr);
    } catch {
      return null;
    }
  },

  getStoredToken(): string | null {
    // Return ID token for API Gateway Cognito authorizer
    return localStorage.getItem('id_token');
  },

  isAuthenticated(): boolean {
    return !!this.getStoredToken();
  },
};
