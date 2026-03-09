import axios, { type AxiosInstance, type AxiosError } from 'axios';
import type { APIError } from '../types';

const API_BASE_URL = import.meta.env.VITE_API_GATEWAY_URL || 'http://localhost:3000';

class APIService {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Request interceptor to add auth token
    this.client.interceptors.request.use(
      (config) => {
        // Use ID token for API Gateway Cognito authorizer
        const token = localStorage.getItem('id_token');
        if (token) {
          config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
      },
      (error) => Promise.reject(error)
    );

    // Response interceptor for error handling
    this.client.interceptors.response.use(
      (response) => response,
      async (error: AxiosError<APIError>) => {
        console.log('API Error interceptor triggered:', {
          status: error.response?.status,
          url: error.config?.url,
          message: error.message
        });
        
        const originalRequest = error.config as any;
        
        // If 401 and we haven't tried to refresh yet
        if (error.response?.status === 401 && !originalRequest._retry) {
          originalRequest._retry = true;
          
          const refreshToken = localStorage.getItem('refresh_token');
          
          // Try to refresh token if we have one
          if (refreshToken) {
            try {
              console.log('Attempting token refresh...');
              const response = await axios.post(`${API_BASE_URL}/auth/refresh`, {
                refresh_token: refreshToken
              });
              
              const { access_token, id_token } = response.data.data;
              
              // Update stored tokens
              localStorage.setItem('access_token', access_token);
              localStorage.setItem('id_token', id_token);
              
              // Update the failed request with new token
              originalRequest.headers.Authorization = `Bearer ${id_token}`;
              
              console.log('Token refreshed successfully, retrying request');
              // Retry the original request
              return this.client(originalRequest);
            } catch (refreshError) {
              // Refresh failed, clear auth and redirect
              console.error('Token refresh failed:', refreshError);
              localStorage.removeItem('access_token');
              localStorage.removeItem('id_token');
              localStorage.removeItem('refresh_token');
              localStorage.removeItem('user');
              window.location.href = '/login';
              return Promise.reject(refreshError);
            }
          } else {
            // No refresh token, clear auth and redirect
            console.log('No refresh token available, redirecting to login');
            localStorage.removeItem('access_token');
            localStorage.removeItem('id_token');
            localStorage.removeItem('refresh_token');
            localStorage.removeItem('user');
            window.location.href = '/login';
          }
        }
        
        // For non-401 errors, just reject without clearing auth
        console.log('Non-401 error, passing through:', error.response?.status);
        return Promise.reject(error);
      }
    );
  }

  getClient(): AxiosInstance {
    return this.client;
  }

  handleError(error: unknown): APIError {
    console.error('API Error:', error); // Add logging
    
    if (axios.isAxiosError(error)) {
      const axiosError = error as AxiosError<APIError>;
      
      console.error('Axios Error Details:', {
        status: axiosError.response?.status,
        statusText: axiosError.response?.statusText,
        data: axiosError.response?.data,
        message: axiosError.message,
        config: {
          url: axiosError.config?.url,
          method: axiosError.config?.method,
          baseURL: axiosError.config?.baseURL
        }
      });
      
      if (axiosError.response?.data) {
        return axiosError.response.data;
      }
      
      // Network error or no response
      if (axiosError.code === 'ERR_NETWORK' || !axiosError.response) {
        return {
          code: 'NETWORK_ERROR',
          message: `Cannot connect to API at ${API_BASE_URL}. Please check if the backend is running.`,
        };
      }
      
      return {
        code: 'NETWORK_ERROR',
        message: axiosError.message || 'Network error occurred',
      };
    }
    return {
      code: 'UNKNOWN_ERROR',
      message: 'An unknown error occurred',
    };
  }
}

export const apiService = new APIService();
export const apiClient = apiService.getClient();
