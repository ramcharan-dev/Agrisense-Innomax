/**
 * TypeScript types for API responses
 */

// Weather API Types
export interface CurrentWeather {
  temperature: number;
  humidity: number;
  rainfall: number;
  wind_speed?: number;
  pressure?: number;
  condition?: string;
  timestamp?: string;
}

export interface WeatherForecast {
  date: string;
  temperature: number;
  humidity: number;
  rainfall: number;
  wind_speed?: number;
  condition?: string;
}

export interface WeatherResponse {
  success: boolean;
  weather: CurrentWeather;
  location?: {
    district: string;
    mandal: string;
  };
}

export interface ForecastResponse {
  success: boolean;
  forecast: WeatherForecast[];
  location?: {
    district: string;
    mandal: string;
  };
}

export interface HistoricalWeather {
  date: string;
  temperature: number;
  humidity: number;
  rainfall: number;
}

export interface HistoricalWeatherResponse {
  success: boolean;
  data: HistoricalWeather[];
}

export interface RainfallAnalysis {
  season: string;
  year: number;
  total_rainfall: number;
  average_rainfall: number;
  days_with_rainfall: number;
  analysis?: string;
}

// Irrigation API Types
export interface IrrigationAdvisory {
  recommendation: string;
  irrigation_needed: boolean;
  water_amount_mm?: number;
  next_irrigation_date?: string;
  soil_moisture_status: string;
  risk_level?: string;
}

export interface IrrigationSchedule {
  schedule: Array<{
    date: string;
    amount_mm: number;
    method: string;
    notes?: string;
  }>;
  total_water_required: number;
  irrigation_method: string;
}

export interface IrrigationRequirements {
  crop_type: string;
  total_water_requirement_mm: number;
  seasonal_requirement: number;
  daily_requirement: number;
  recommendations: string[];
}

export interface WaterStressAnalysis {
  stress_level: string;
  current_moisture: number;
  optimal_moisture: number;
  deficit: number;
  recommendations: string[];
}

// Soil Health API Types
export interface SoilHealthCard {
  shc_id?: string;
  field_id: string;
  land_parcel_id: string;
  farmer_id?: string;
  district: string;
  mandal: string;
  village: string;
  survey_number?: string;
  test_date: string;
  lab_name?: string;
  sample_id?: string;
  nitrogen_n?: number;
  phosphorus_p?: number;
  potassium_k?: number;
  sulphur_s?: number;
  calcium_ca?: number;
  magnesium_mg?: number;
  zinc_zn?: number;
  boron_b?: number;
  iron_fe?: number;
  manganese_mn?: number;
  copper_cu?: number;
  ph?: number;
  ec?: number;
  organic_carbon?: number;
  soil_texture?: string;
  soil_type?: string;
  agro_climatic_zone?: string;
  ndvi?: number;
  satellite_date?: string;
  lab_recommendations?: string;
  created_at?: string;
  updated_at?: string;
}

// Fertilizer Recommendation Types
export interface FertilizerItem {
  name: string;
  dosage: number;
  unit: string;
  timing: string;
  cost?: number;
}

export interface FertilizerRecommendation {
  fertilizers: FertilizerItem[];
  organic?: FertilizerItem[];
  micronutrients?: FertilizerItem[];
  total_cost?: number;
  confidence?: number;
  recommendations?: string[];
  crop_type?: string;
  crop_stage?: string;
  area_acres?: number;
}

export interface CropRecommendation {
  crop_name: string;
  suitability_score: number;
  fertilizer_plan?: FertilizerRecommendation;
  planting_date?: string;
  harvest_date?: string;
  expected_yield?: number;
}

// Crop Recommendation Request
export interface CropRecommendationRequest {
  soil_data: {
    nitrogen: number;
    phosphorus: number;
    potassium: number;
    ph: number;
    organic_matter?: number;
  };
  area_acres: number;
  district?: string;
  mandal?: string;
  use_current_weather?: boolean;
}

// Fertilizer AI Request
export interface FertilizerAIRequest {
  crop_type: string;
  area_acres: number;
  soil_n?: number;
  soil_p?: number;
  soil_k?: number;
  soil_ph?: number;
  crop_stage?: string;
  soil_type?: string;
  organic_matter?: number;
  district?: string;
  mandal?: string;
}

