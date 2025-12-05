/**
 * Recommendations API Service
 * Handles fertilizer and crop recommendation API calls
 */
import { createApiUrl, createHeaders } from './config';
import type {
  FertilizerRecommendation,
  CropRecommendation,
  FertilizerAIRequest,
  CropRecommendationRequest,
} from './types';

/**
 * Get AI-powered fertilizer recommendation
 */
export const getAIFertilizerRecommendation = async (
  data: FertilizerAIRequest
): Promise<FertilizerRecommendation> => {
  const url = createApiUrl('api/fertilizer-ai/ai-fertilizer-recommendation');
  const response = await fetch(url, {
    method: 'POST',
    headers: createHeaders(),
    body: JSON.stringify(data),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Failed to get fertilizer recommendation' }));
    throw new Error(error.detail || error.message || 'Failed to get fertilizer recommendation');
  }

  const result = await response.json();
  
  // Backend returns { success: true, recommendation: {...} }
  const recommendation = result.recommendation || result;
  
  // Transform fertilizer_products to fertilizers array
  const fertilizers = (recommendation.fertilizer_products || []).map((product: any) => ({
    name: product.name || product.fertilizer_name,
    dosage: product.quantity_kg || product.dosage || 0,
    unit: 'kg/acre',
    timing: product.timing || product.application_timing || 'As per schedule',
    cost: product.cost || 0,
  }));
  
  // Extract organic fertilizers if available
  const organic = fertilizers.filter((f: any) => 
    f.name.toLowerCase().includes('manure') || 
    f.name.toLowerCase().includes('compost') ||
    f.name.toLowerCase().includes('organic')
  );
  
  // Extract micronutrients
  const micronutrients = fertilizers.filter((f: any) => 
    f.name.toLowerCase().includes('zinc') ||
    f.name.toLowerCase().includes('boron') ||
    f.name.toLowerCase().includes('iron') ||
    f.name.toLowerCase().includes('manganese') ||
    f.name.toLowerCase().includes('copper')
  );
  
  // Main fertilizers (non-organic, non-micronutrient)
  const mainFertilizers = fertilizers.filter((f: any) => 
    !organic.includes(f) && !micronutrients.includes(f)
  );
  
  // Extract recommendations from detailed_advisory or ai_insights
  const recommendations = [];
  if (recommendation.detailed_advisory) {
    recommendations.push(recommendation.detailed_advisory);
  }
  if (recommendation.ai_insights && Array.isArray(recommendation.ai_insights)) {
    recommendations.push(...recommendation.ai_insights);
  }
  
  return {
    fertilizers: mainFertilizers,
    organic: organic,
    micronutrients: micronutrients,
    total_cost: recommendation.total_cost_for_area || recommendation.total_cost_per_acre || 0,
    confidence: recommendation.confidence_score || 0.92,
    recommendations: recommendations,
    crop_type: recommendation.crop_type || data.crop_type,
    crop_stage: data.crop_stage,
    area_acres: recommendation.area_acres || data.area_acres,
    application_schedule: recommendation.application_schedule || [],
  };
};

/**
 * Get crop recommendations
 */
export const getCropRecommendations = async (
  data: CropRecommendationRequest
): Promise<{ recommendations: CropRecommendation[] }> => {
  const url = createApiUrl('api/crop-recommendation/recommend-crops');
  const response = await fetch(url, {
    method: 'POST',
    headers: createHeaders(),
    body: JSON.stringify({
      ...data,
      use_current_weather: data.use_current_weather ?? true,
    }),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Failed to get crop recommendations' }));
    throw new Error(error.detail || error.message || 'Failed to get crop recommendations');
  }

  const result = await response.json();
  return {
    recommendations: result.recommendations || [],
  };
};

/**
 * Get quick crop recommendation (via query params)
 */
export const getQuickCropRecommendation = async (params: {
  n: number;
  p: number;
  k: number;
  ph: number;
  district?: string;
  mandal?: string;
}): Promise<any> => {
  const queryParams = new URLSearchParams({
    n: params.n.toString(),
    p: params.p.toString(),
    k: params.k.toString(),
    ph: params.ph.toString(),
  });
  if (params.district) queryParams.append('district', params.district);
  if (params.mandal) queryParams.append('mandal', params.mandal);

  const url = createApiUrl(`api/crop-recommendation/quick-recommendation?${queryParams.toString()}`);
  const response = await fetch(url, {
    method: 'GET',
    headers: createHeaders(),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Failed to get quick recommendation' }));
    throw new Error(error.detail || error.message || 'Failed to get quick recommendation');
  }

  return response.json();
};

/**
 * Get supported crops
 */
export const getSupportedCrops = async (): Promise<string[]> => {
  const url = createApiUrl('api/crop-recommendation/supported-crops');
  const response = await fetch(url, {
    method: 'GET',
    headers: createHeaders(),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Failed to get supported crops' }));
    throw new Error(error.detail || error.message || 'Failed to get supported crops');
  }

  const result = await response.json();
  return result.crops || [];
};

/**
 * Get crop details
 */
export const getCropDetails = async (cropName: string): Promise<any> => {
  const url = createApiUrl(`api/crop-recommendation/crop-details/${cropName}`);
  const response = await fetch(url, {
    method: 'GET',
    headers: createHeaders(),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Failed to get crop details' }));
    throw new Error(error.detail || error.message || 'Failed to get crop details');
  }

  return response.json();
};

