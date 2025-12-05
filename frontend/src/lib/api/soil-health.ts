/**
 * Soil Health API Service
 * Handles all soil health-related API calls
 */
import { createApiUrl, createHeaders } from './config';
import type { SoilHealthCard } from './types';

/**
 * Create a new soil health card
 * Note: Requires authentication
 */
export const createSoilHealthCard = async (data: SoilHealthCard): Promise<SoilHealthCard> => {
  const url = createApiUrl('api/soil-health/');
  const response = await fetch(url, {
    method: 'POST',
    headers: createHeaders(true), // Include auth token
    body: JSON.stringify(data),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Failed to create soil health card' }));
    throw new Error(error.detail || error.message || 'Failed to create soil health card');
  }

  return response.json();
};

/**
 * Get all soil health cards for a field
 * Note: Requires authentication
 */
export const getSoilHealthCardsByField = async (fieldId: string): Promise<SoilHealthCard[]> => {
  const url = createApiUrl(`api/soil-health/field/${fieldId}`);
  const response = await fetch(url, {
    method: 'GET',
    headers: createHeaders(true), // Include auth token
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Failed to fetch soil health cards' }));
    throw new Error(error.detail || error.message || 'Failed to fetch soil health cards');
  }

  return response.json();
};

/**
 * Get a specific soil health card by ID
 * Note: Requires authentication
 */
export const getSoilHealthCard = async (shcId: string): Promise<SoilHealthCard> => {
  const url = createApiUrl(`api/soil-health/${shcId}`);
  const response = await fetch(url, {
    method: 'GET',
    headers: createHeaders(true), // Include auth token
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Failed to fetch soil health card' }));
    throw new Error(error.detail || error.message || 'Failed to fetch soil health card');
  }

  return response.json();
};

