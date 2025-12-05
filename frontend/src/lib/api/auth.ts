/**
 * Authentication API Service
 * Handles login and registration
 */
import { createApiUrl, createHeaders } from './config';

export interface LoginRequest {
  phone: string;
  password: string;
}

export interface RegisterRequest {
  phone: string;
  name: string;
  password: string;
  email?: string;
  role?: 'farmer' | 'officer' | 'admin';
  language?: 'te' | 'en';
  village?: string;
  mandal?: string;
  district?: string;
}

export interface User {
  user_id: string;
  phone: string;
  name: string;
  email?: string;
  role: string;
  language: string;
  village?: string;
  mandal?: string;
  district?: string;
  is_active: boolean;
  created_at: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  user: User;
}

/**
 * Login user
 */
export const login = async (credentials: LoginRequest): Promise<LoginResponse> => {
  const url = createApiUrl('api/auth/login');
  const response = await fetch(url, {
    method: 'POST',
    headers: createHeaders(),
    body: JSON.stringify(credentials),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Login failed' }));
    throw new Error(error.detail || error.message || 'Login failed');
  }

  const data = await response.json();
  
  // Store token in localStorage
  if (data.access_token) {
    localStorage.setItem('auth_token', data.access_token);
    localStorage.setItem('user', JSON.stringify(data.user));
  }
  
  return data;
};

/**
 * Register new user
 */
export const register = async (userData: RegisterRequest): Promise<User> => {
  const url = createApiUrl('api/auth/register');
  const response = await fetch(url, {
    method: 'POST',
    headers: createHeaders(),
    body: JSON.stringify(userData),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Registration failed' }));
    throw new Error(error.detail || error.message || 'Registration failed');
  }

  return response.json();
};

/**
 * Logout user
 */
export const logout = (): void => {
  localStorage.removeItem('auth_token');
  localStorage.removeItem('user');
};

/**
 * Get current user from localStorage
 */
export const getCurrentUser = (): User | null => {
  const userStr = localStorage.getItem('user');
  if (!userStr) return null;
  try {
    return JSON.parse(userStr);
  } catch {
    return null;
  }
};

/**
 * Check if user is authenticated
 */
export const isAuthenticated = (): boolean => {
  return !!localStorage.getItem('auth_token');
};

