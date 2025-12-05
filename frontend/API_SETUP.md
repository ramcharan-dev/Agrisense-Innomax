# API Integration Setup Guide

## Overview

The frontend is now connected to the backend API to fetch real data. All API services are located in `src/lib/api/`.

## API Configuration

The API base URL is configured in `src/lib/api/config.ts`. By default, it points to `http://localhost:8000`.

To change the API URL, you can:
1. Set the environment variable `VITE_API_BASE_URL` in a `.env` file
2. Or modify the default value in `config.ts`

Example `.env` file:
```
VITE_API_BASE_URL=http://localhost:8000
```

## Available API Services

### Weather API (`src/lib/api/weather.ts`)
- `getCurrentWeather(district, mandal)` - Get current weather data
- `getWeatherForecast(district, mandal, days)` - Get weather forecast
- `getHistoricalWeather(district, mandal, startDate, endDate)` - Get historical weather
- `getRainfallAnalysis(district, season, year)` - Get rainfall analysis
- `getCropSuitability(district, cropName, season)` - Get crop suitability
- `getDiseaseAlerts(district, mandal)` - Get disease weather alerts

### Irrigation API (`src/lib/api/irrigation.ts`)
- `getIrrigationAdvisory(data)` - Get irrigation advisory
- `createIrrigationSchedule(data)` - Create irrigation schedule
- `getIrrigationRequirements(cropType, options)` - Get crop irrigation requirements
- `getWaterStressAnalysis(data)` - Get water stress analysis
- `getIrrigationEfficiency(data)` - Get irrigation efficiency recommendations

### Soil Health API (`src/lib/api/soil-health.ts`)
- `createSoilHealthCard(data)` - Create a new soil health card (requires auth)
- `getSoilHealthCardsByField(fieldId)` - Get all soil health cards for a field (requires auth)
- `getSoilHealthCard(shcId)` - Get a specific soil health card (requires auth)

### Recommendations API (`src/lib/api/recommendations.ts`)
- `getAIFertilizerRecommendation(data)` - Get AI-powered fertilizer recommendations
- `getCropRecommendations(data)` - Get crop recommendations
- `getQuickCropRecommendation(params)` - Get quick crop recommendation
- `getSupportedCrops()` - Get list of supported crops
- `getCropDetails(cropName)` - Get detailed crop information

## Usage Example

```typescript
import { getAIFertilizerRecommendation } from '@/lib/api/recommendations';
import { getCurrentWeather } from '@/lib/api/weather';

// Get fertilizer recommendations
const recommendation = await getAIFertilizerRecommendation({
  crop_type: 'paddy',
  area_acres: 2.5,
  soil_n: 250,
  soil_p: 15,
  soil_k: 180,
  soil_ph: 6.5,
  crop_stage: 'vegetative',
  soil_type: 'red_soil',
  district: 'NTR',
  mandal: 'Tiruvuru',
});

// Get weather data
const weather = await getCurrentWeather('NTR', 'Tiruvuru');
```

## Error Handling

All API functions throw errors that should be caught:

```typescript
try {
  const data = await getAIFertilizerRecommendation({...});
} catch (error) {
  console.error('API Error:', error.message);
  // Handle error in UI
}
```

## Authentication

Some endpoints (like Soil Health) require authentication. The token is stored in `localStorage` with the key `auth_token`. The API services automatically include the token in headers when `createHeaders(true)` is used.

## Running the Application

1. **Start the backend server:**
   ```bash
   cd backend
   python -m uvicorn app.main:app --reload
   ```
   Backend runs on `http://localhost:8000`

2. **Start the frontend server:**
   ```bash
   cd frontend
   npm run dev
   ```
   Frontend runs on `http://localhost:8080`

3. **Access the application:**
   Open `http://localhost:8080` in your browser

## CORS Configuration

The backend CORS is configured to allow requests from:
- `http://localhost:5173` (Vite default)
- `http://localhost:8080` (Current frontend port)
- `http://127.0.0.1:5173`
- `http://127.0.0.1:8080`

If you change the frontend port, update the CORS configuration in `backend/app/main.py`.

## TypeScript Types

All API response types are defined in `src/lib/api/types.ts`. Use these types for type safety:

```typescript
import type { FertilizerRecommendation, WeatherResponse } from '@/lib/api/types';
```

