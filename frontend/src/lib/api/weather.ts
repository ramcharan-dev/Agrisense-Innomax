/**
 * Weather API Service
 * Handles all weather-related API calls
 */
import { createApiUrl, createHeaders, ApiResponse } from './config';
import type {
  WeatherResponse,
  ForecastResponse,
  HistoricalWeatherResponse,
  RainfallAnalysis,
} from './types';

/**
 * Get current weather data for a district and mandal
 */
export const getCurrentWeather = async (
  district: string,
  mandal: string
): Promise<WeatherResponse> => {
  const url = createApiUrl(`api/weather/weather/current/${district}/${mandal}`);
  const response = await fetch(url, {
    method: 'GET',
    headers: createHeaders(),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Failed to fetch weather data' }));
    throw new Error(error.detail || error.message || 'Failed to fetch weather data');
  }

  return response.json();
};

/**
 * Get weather forecast for a district and mandal
 */
export const getWeatherForecast = async (
  district: string,
  mandal: string,
  days: number = 7
): Promise<ForecastResponse> => {
  const url = createApiUrl(`api/weather/weather/forecast/${district}/${mandal}?days=${days}`);
  const response = await fetch(url, {
    method: 'GET',
    headers: createHeaders(),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Failed to fetch forecast' }));
    throw new Error(error.detail || error.message || 'Failed to fetch forecast');
  }

  return response.json();
};

/**
 * Get historical weather data
 */
export const getHistoricalWeather = async (
  district: string,
  mandal: string,
  startDate: string,
  endDate: string
): Promise<HistoricalWeatherResponse> => {
  const url = createApiUrl(
    `api/weather/weather/historical/${district}/${mandal}?start_date=${startDate}&end_date=${endDate}`
  );
  const response = await fetch(url, {
    method: 'GET',
    headers: createHeaders(),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Failed to fetch historical data' }));
    throw new Error(error.detail || error.message || 'Failed to fetch historical data');
  }

  return response.json();
};

/**
 * Get rainfall analysis for a district
 */
export const getRainfallAnalysis = async (
  district: string,
  season: 'Rabi' | 'Kharif',
  year: number
): Promise<RainfallAnalysis> => {
  const url = createApiUrl(
    `api/weather/weather/rainfall-analysis/${district}?season=${season}&year=${year}`
  );
  const response = await fetch(url, {
    method: 'GET',
    headers: createHeaders(),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Failed to fetch rainfall analysis' }));
    throw new Error(error.detail || error.message || 'Failed to fetch rainfall analysis');
  }

  return response.json();
};

/**
 * Get crop suitability based on weather
 */
export const getCropSuitability = async (
  district: string,
  cropName: string,
  season: 'Rabi' | 'Kharif'
): Promise<any> => {
  const url = createApiUrl(
    `api/weather/weather/crop-suitability/${district}/${cropName}?season=${season}`
  );
  const response = await fetch(url, {
    method: 'GET',
    headers: createHeaders(),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Failed to fetch crop suitability' }));
    throw new Error(error.detail || error.message || 'Failed to fetch crop suitability');
  }

  return response.json();
};

/**
 * Get disease weather alerts
 */
export const getDiseaseAlerts = async (
  district: string,
  mandal: string
): Promise<any> => {
  const url = createApiUrl(`api/weather/weather/disease-alerts/${district}/${mandal}`);
  const response = await fetch(url, {
    method: 'GET',
    headers: createHeaders(),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Failed to fetch disease alerts' }));
    throw new Error(error.detail || error.message || 'Failed to fetch disease alerts');
  }

  return response.json();
};

