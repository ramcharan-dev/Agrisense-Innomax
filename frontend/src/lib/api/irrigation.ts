/**
 * Irrigation API Service
 * Handles all irrigation-related API calls
 */
import { createApiUrl, createHeaders } from './config';
import type {
  IrrigationAdvisory,
  IrrigationSchedule,
  IrrigationRequirements,
  WaterStressAnalysis,
} from './types';

/**
 * Get irrigation advisory
 */
export const getIrrigationAdvisory = async (data: {
  district: string;
  mandal: string;
  crop_type: string;
  crop_stage: string;
  soil_moisture?: number;
  soil_type?: string;
}): Promise<IrrigationAdvisory> => {
  const url = createApiUrl('api/irrigation/irrigation-advisory');
  const response = await fetch(url, {
    method: 'POST',
    headers: createHeaders(),
    body: JSON.stringify({
      district: data.district,
      mandal: data.mandal,
      crop_type: data.crop_type,
      crop_stage: data.crop_stage,
      soil_moisture: data.soil_moisture || 50.0,
      soil_type: data.soil_type || 'red_soil',
    }),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Failed to get irrigation advisory' }));
    throw new Error(error.detail || error.message || 'Failed to get irrigation advisory');
  }

  const result = await response.json();
  
  // Backend returns { success: true, advisory: {...} }
  const advisory = result.advisory || result;
  
  // Extract irrigation calculation data
  const irrigationCalc = advisory.irrigation_calculation || {};
  const waterStress = advisory.water_stress_indicators || {};
  
  // Build recommendation message
  let recommendation = 'Irrigation advisory available';
  if (irrigationCalc.schedule) {
    recommendation = irrigationCalc.schedule;
  } else if (irrigationCalc.irrigation_requirement_mm) {
    recommendation = `Irrigation requirement: ${irrigationCalc.irrigation_requirement_mm} mm/day`;
  }
  
  // Determine if irrigation is needed
  const irrigation_needed = irrigationCalc.irrigation_requirement_mm > 0;
  
  // Get soil moisture status from water stress indicators
  let soil_moisture_status = 'Normal';
  if (waterStress.stress_level) {
    soil_moisture_status = waterStress.stress_level;
  } else if (advisory.crop_info?.current_soil_moisture) {
    const moisture = advisory.crop_info.current_soil_moisture;
    if (moisture < 30) soil_moisture_status = 'Low';
    else if (moisture > 70) soil_moisture_status = 'High';
    else soil_moisture_status = 'Normal';
  }
  
  // Transform to match our type
  return {
    recommendation: recommendation,
    irrigation_needed: irrigation_needed,
    water_amount_mm: irrigationCalc.irrigation_requirement_mm,
    next_irrigation_date: irrigationCalc.next_irrigation_date,
    soil_moisture_status: soil_moisture_status,
    risk_level: waterStress.risk_level || (irrigation_needed ? 'Medium' : 'Low'),
    full_data: advisory, // Include full data for advanced use
  };
};

/**
 * Create irrigation schedule
 */
export const createIrrigationSchedule = async (data: {
  district: string;
  mandal: string;
  crop_type: string;
  crop_stage: string;
  soil_type?: string;
  area_hectares?: number;
  irrigation_method?: string;
}): Promise<IrrigationSchedule> => {
  const url = createApiUrl('api/irrigation/irrigation-schedule');
  const response = await fetch(url, {
    method: 'POST',
    headers: createHeaders(),
    body: JSON.stringify({
      district: data.district,
      mandal: data.mandal,
      crop_type: data.crop_type,
      crop_stage: data.crop_stage,
      soil_type: data.soil_type || 'red_soil',
      area_hectares: data.area_hectares || 1.0,
      irrigation_method: data.irrigation_method || 'flood',
    }),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Failed to create irrigation schedule' }));
    throw new Error(error.detail || error.message || 'Failed to create irrigation schedule');
  }

  return response.json();
};

/**
 * Get crop irrigation requirements
 */
export const getIrrigationRequirements = async (
  cropType: string,
  options?: {
    soil_type?: string;
    district?: string;
    mandal?: string;
  }
): Promise<IrrigationRequirements> => {
  const params = new URLSearchParams();
  if (options?.soil_type) params.append('soil_type', options.soil_type);
  if (options?.district) params.append('district', options.district);
  if (options?.mandal) params.append('mandal', options.mandal);

  const url = createApiUrl(
    `api/irrigation/irrigation-requirements/${cropType}${params.toString() ? '?' + params.toString() : ''}`
  );
  const response = await fetch(url, {
    method: 'GET',
    headers: createHeaders(),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Failed to get irrigation requirements' }));
    throw new Error(error.detail || error.message || 'Failed to get irrigation requirements');
  }

  return response.json();
};

/**
 * Get water stress analysis
 */
export const getWaterStressAnalysis = async (data: {
  district: string;
  mandal: string;
  crop_type: string;
  crop_stage: string;
  soil_moisture?: number;
}): Promise<WaterStressAnalysis> => {
  const params = new URLSearchParams({
    district: data.district,
    mandal: data.mandal,
    crop_type: data.crop_type,
    crop_stage: data.crop_stage,
  });
  if (data.soil_moisture !== undefined) {
    params.append('soil_moisture', data.soil_moisture.toString());
  }

  const url = createApiUrl(`api/irrigation/water-stress-analysis?${params.toString()}`);
  const response = await fetch(url, {
    method: 'GET',
    headers: createHeaders(),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Failed to get water stress analysis' }));
    throw new Error(error.detail || error.message || 'Failed to get water stress analysis');
  }

  return response.json();
};

/**
 * Get irrigation efficiency recommendations
 */
export const getIrrigationEfficiency = async (data: {
  crop_type: string;
  soil_type?: string;
  irrigation_method?: string;
  area_hectares?: number;
}): Promise<any> => {
  const params = new URLSearchParams({
    crop_type: data.crop_type,
  });
  if (data.soil_type) params.append('soil_type', data.soil_type);
  if (data.irrigation_method) params.append('irrigation_method', data.irrigation_method);
  if (data.area_hectares) params.append('area_hectares', data.area_hectares.toString());

  const url = createApiUrl(`api/irrigation/irrigation-efficiency?${params.toString()}`);
  const response = await fetch(url, {
    method: 'GET',
    headers: createHeaders(),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Failed to get irrigation efficiency' }));
    throw new Error(error.detail || error.message || 'Failed to get irrigation efficiency');
  }

  return response.json();
};

