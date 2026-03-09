import { createContext, useContext, useState, useEffect, type ReactNode } from 'react';
import { authService } from '../services/authService';
import type { User, LoginCredentials, SignupData, SignupResponse, VerifyEmailData, AuthResponse } from '../types';

interface AuthContextType {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (credentials: LoginCredentials) => Promise<void>;
  signup: (data: SignupData) => Promise<SignupResponse>;
  verifyEmail: (data: VerifyEmailData) => Promise<void>;
  loginWithGoogle: (token: string) => Promise<void>;
  createGuestSession: () => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    // Check for stored auth on mount
    const storedUser = authService.getStoredUser();
    if (storedUser) {
      setUser(storedUser);
    }
    setIsLoading(false);
  }, []);

  const handleAuthResponse = (authResponse: AuthResponse) => {
    authService.saveAuthData(authResponse);
    // Get the user object that was created and stored
    const user = authService.getStoredUser();
    setUser(user);
  };

  const login = async (credentials: LoginCredentials) => {
    const authResponse = await authService.login(credentials);
    handleAuthResponse(authResponse);
  };

  const signup = async (data: SignupData): Promise<SignupResponse> => {
    const signupResponse = await authService.signup(data);
    return signupResponse;
  };

  const verifyEmail = async (data: VerifyEmailData) => {
    // Just verify the email, don't authenticate
    await authService.verifyEmail(data);
    // User will need to sign in after verification
  };

  const loginWithGoogle = async (token: string) => {
    const authResponse = await authService.loginWithGoogle(token);
    handleAuthResponse(authResponse);
  };

  const createGuestSession = async () => {
    const authResponse = await authService.createGuestSession();
    handleAuthResponse(authResponse);
  };

  const logout = () => {
    authService.logout();
    setUser(null);
  };

  const value: AuthContextType = {
    user,
    isAuthenticated: !!user,
    isLoading,
    login,
    signup,
    verifyEmail,
    loginWithGoogle,
    createGuestSession,
    logout,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}
