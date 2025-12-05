"""
Weather-Based Agricultural Recommendation System
Integrates weather data with fertilizer and crop management recommendations
"""

from datetime import datetime, timedelta
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)

class WeatherBasedRecommender:
    def __init__(self):
        self.crop_weather_requirements = {
            'rice': {
                'optimal_temp_range': (20, 35),
                'optimal_humidity_range': (70, 85),
                'rainfall_requirement': 1000,  # mm per season
                'critical_stages': {
                    'nursery': {'temp_range': (25, 30), 'duration': 25},
                    'transplanting': {'temp_range': (25, 32), 'rainfall_needed': True},
                    'tillering': {'temp_range': (22, 30), 'humidity_critical': True},
                    'panicle_initiation': {'temp_range': (25, 32), 'water_critical': True},
                    'flowering': {'temp_range': (26, 34), 'temp_sensitive': True},
                    'maturity': {'temp_range': (22, 30), 'dry_weather_preferred': True}
                }
            },
            'wheat': {
                'optimal_temp_range': (15, 25),
                'optimal_humidity_range': (50, 70),
                'rainfall_requirement': 400,  # mm per season
                'critical_stages': {
                    'germination': {'temp_range': (12, 20), 'moisture_critical': True},
                    'tillering': {'temp_range': (15, 22), 'nutrient_critical': True},
                    'booting': {'temp_range': (18, 25), 'temp_sensitive': True},
                    'flowering': {'temp_range': (20, 25), 'temp_sensitive': True},
                    'grain_filling': {'temp_range': (22, 28), 'dry_weather_preferred': True}
                }
            },
            'corn': {
                'optimal_temp_range': (18, 32),
                'optimal_humidity_range': (55, 75),
                'rainfall_requirement': 600,  # mm per season
                'critical_stages': {
                    'germination': {'temp_range': (15, 25), 'moisture_critical': True},
                    'vegetative': {'temp_range': (20, 30), 'water_critical': True},
                    'tasseling': {'temp_range': (22, 30), 'temp_sensitive': True},
                    'silking': {'temp_range': (23, 32), 'temp_sensitive': True},
                    'grain_filling': {'temp_range': (20, 28), 'water_critical': True}
                }
            },
            'tomato': {
                'optimal_temp_range': (18, 28),
                'optimal_humidity_range': (60, 80),
                'rainfall_requirement': 400,  # mm per season
                'critical_stages': {
                    'seedling': {'temp_range': (18, 25), 'humidity_critical': True},
                    'vegetative': {'temp_range': (20, 28), 'nutrient_critical': True},
                    'flowering': {'temp_range': (22, 28), 'temp_sensitive': True},
                    'fruit_set': {'temp_range': (20, 26), 'temp_sensitive': True},
                    'fruit_development': {'temp_range': (22, 28), 'water_critical': True}
                }
            },
            'cotton': {
                'optimal_temp_range': (20, 35),
                'optimal_humidity_range': (50, 70),
                'rainfall_requirement': 700,  # mm per season
                'critical_stages': {
                    'germination': {'temp_range': (18, 30), 'moisture_critical': True},
                    'vegetative': {'temp_range': (22, 32), 'water_critical': True},
                    'flowering': {'temp_range': (25, 35), 'temp_sensitive': True},
                    'boll_development': {'temp_range': (22, 32), 'water_critical': True},
                    'boll_opening': {'temp_range': (25, 35), 'dry_weather_preferred': True}
                }
            }
        }

    def generate_weather_recommendations(self, crop_type: str, current_weather: Dict, 
                                       forecast_data: List[Dict], field_area_acres: float = 1.0) -> Dict:
        """
        Generate comprehensive weather-based agricultural recommendations
        
        Args:
            crop_type: Type of crop (rice, wheat, corn, etc.)
            current_weather: Current weather data
            forecast_data: 7-day forecast data
            field_area_acres: Field area in acres
            
        Returns:
            Dictionary with weather-based recommendations
        """
        crop_type = crop_type.lower()
        if crop_type not in self.crop_weather_requirements:
            crop_type = 'rice'  # Default to rice
        
        crop_requirements = self.crop_weather_requirements[crop_type]
        
        # Analyze current conditions
        current_analysis = self._analyze_current_conditions(
            current_weather, crop_requirements
        )
        
        # Analyze forecast
        forecast_analysis = self._analyze_forecast(
            forecast_data, crop_requirements
        )
        
        # Generate fertilizer timing recommendations
        fertilizer_recommendations = self._generate_fertilizer_recommendations(
            current_weather, forecast_data, crop_type, current_analysis
        )
        
        # Generate irrigation recommendations
        irrigation_recommendations = self._generate_irrigation_recommendations(
            current_weather, forecast_data, crop_type, field_area_acres
        )
        
        # Generate pest and disease alerts
        pest_disease_alerts = self._generate_pest_disease_alerts(
            current_weather, forecast_data, crop_type
        )
        
        # Generate field operation recommendations
        field_operations = self._assess_field_operations(
            current_weather, forecast_data
        )
        
        # Generate crop stage specific recommendations
        crop_stage_recommendations = self._generate_crop_stage_recommendations(
            current_weather, forecast_data, crop_type
        )
        
        # Generate weather risk assessment
        risk_assessment = self._assess_weather_risks(
            current_weather, forecast_data, crop_type
        )
        
        return {
            'crop_type': crop_type,
            'field_area_acres': field_area_acres,
            'analysis_timestamp': datetime.now().isoformat(),
            'current_conditions_analysis': current_analysis,
            'forecast_analysis': forecast_analysis,
            'fertilizer_recommendations': fertilizer_recommendations,
            'irrigation_recommendations': irrigation_recommendations,
            'pest_disease_alerts': pest_disease_alerts,
            'field_operations_recommendations': field_operations,
            'crop_stage_recommendations': crop_stage_recommendations,
            'weather_risk_assessment': risk_assessment,
            'overall_advisory': self._generate_overall_advisory(
                current_analysis, forecast_analysis, risk_assessment
            )
        }

    def _analyze_current_conditions(self, weather_data: Dict, crop_requirements: Dict) -> Dict:
        """Analyze current weather conditions against crop requirements"""
        temp = weather_data.get('temperature', 25)
        humidity = weather_data.get('humidity', 60)
        rainfall = weather_data.get('rainfall', 0)
        wind_speed = weather_data.get('wind_speed', 5)
        
        optimal_temp = crop_requirements['optimal_temp_range']
        optimal_humidity = crop_requirements['optimal_humidity_range']
        
        temp_status = 'optimal' if optimal_temp[0] <= temp <= optimal_temp[1] else 'suboptimal'
        humidity_status = 'optimal' if optimal_humidity[0] <= humidity <= optimal_humidity[1] else 'suboptimal'
        
        stress_factors = []
        if temp < optimal_temp[0]:
            stress_factors.append('low_temperature')
        elif temp > optimal_temp[1]:
            stress_factors.append('high_temperature')
        
        if humidity < optimal_humidity[0]:
            stress_factors.append('low_humidity')
        elif humidity > optimal_humidity[1]:
            stress_factors.append('high_humidity')
        
        if rainfall > 50:
            stress_factors.append('excess_rainfall')
        
        return {
            'temperature': {
                'current': temp,
                'status': temp_status,
                'optimal_range': optimal_temp,
                'deviation': min(temp - optimal_temp[1], optimal_temp[0] - temp) if temp_status == 'suboptimal' else 0
            },
            'humidity': {
                'current': humidity,
                'status': humidity_status,
                'optimal_range': optimal_humidity,
                'deviation': min(humidity - optimal_humidity[1], optimal_humidity[0] - humidity) if humidity_status == 'suboptimal' else 0
            },
            'rainfall': {
                'current': rainfall,
                'status': 'adequate' if 5 <= rainfall <= 30 else 'excess' if rainfall > 30 else 'deficient'
            },
            'wind_speed': wind_speed,
            'stress_factors': stress_factors,
            'overall_suitability': 'excellent' if len(stress_factors) == 0 else 'good' if len(stress_factors) == 1 else 'poor'
        }

    def _analyze_forecast(self, forecast_data: List[Dict], crop_requirements: Dict) -> Dict:
        """Analyze weather forecast for the next 7 days"""
        if not forecast_data:
            return {'status': 'no_data'}
        
        # Calculate forecast averages
        avg_temp = sum(day.get('temperature', 25) for day in forecast_data) / len(forecast_data)
        avg_humidity = sum(day.get('humidity', 60) for day in forecast_data) / len(forecast_data)
        total_rainfall = sum(day.get('rainfall', 0) for day in forecast_data)
        rainy_days = len([day for day in forecast_data if day.get('rainfall', 0) > 2.5])
        
        # Count extreme weather days
        extreme_heat_days = len([day for day in forecast_data if day.get('temperature', 25) > 35])
        heavy_rain_days = len([day for day in forecast_data if day.get('rainfall', 0) > 50])
        
        # Identify favorable periods
        favorable_days = 0
        for day in forecast_data:
            temp = day.get('temperature', 25)
            humidity = day.get('humidity', 60)
            rainfall = day.get('rainfall', 0)
            
            if (crop_requirements['optimal_temp_range'][0] <= temp <= crop_requirements['optimal_temp_range'][1] and
                crop_requirements['optimal_humidity_range'][0] <= humidity <= crop_requirements['optimal_humidity_range'][1] and
                rainfall <= 30):
                favorable_days += 1
        
        return {
            'period_summary': {
                'average_temperature': avg_temp,
                'average_humidity': avg_humidity,
                'total_rainfall': total_rainfall,
                'rainy_days': rainy_days,
                'favorable_days': favorable_days,
                'total_days': len(forecast_data)
            },
            'extreme_events': {
                'extreme_heat_days': extreme_heat_days,
                'heavy_rain_days': heavy_rain_days
            },
            'trend_analysis': self._analyze_forecast_trends(forecast_data),
            'recommendation_summary': self._summarize_forecast_recommendations(
                favorable_days, extreme_heat_days, heavy_rain_days, len(forecast_data)
            )
        }

    def _analyze_forecast_trends(self, forecast_data: List[Dict]) -> Dict:
        """Analyze trends in forecast data"""
        if len(forecast_data) < 3:
            return {'status': 'insufficient_data'}
        
        temps = [day.get('temperature', 25) for day in forecast_data]
        rainfall = [day.get('rainfall', 0) for day in forecast_data]
        
        # Simple trend calculation
        temp_trend = temps[-1] - temps[0]
        rainfall_trend = sum(rainfall[-3:]) - sum(rainfall[:3])
        
        return {
            'temperature_trend': 'warming' if temp_trend > 2 else 'cooling' if temp_trend < -2 else 'stable',
            'rainfall_trend': 'increasing' if rainfall_trend > 10 else 'decreasing' if rainfall_trend < -10 else 'stable',
            'pattern': self._identify_weather_pattern(forecast_data)
        }

    def _identify_weather_pattern(self, forecast_data: List[Dict]) -> str:
        """Identify dominant weather pattern"""
        rainy_days = len([day for day in forecast_data if day.get('rainfall', 0) > 5])
        hot_days = len([day for day in forecast_data if day.get('temperature', 25) > 32])
        
        if rainy_days > len(forecast_data) * 0.6:
            return 'rainy_period'
        elif hot_days > len(forecast_data) * 0.6:
            return 'heat_wave'
        elif rainy_days == 0 and hot_days == 0:
            return 'dry_stable'
        else:
            return 'mixed_conditions'

    def _summarize_forecast_recommendations(self, favorable_days: int, extreme_heat_days: int, 
                                           heavy_rain_days: int, total_days: int) -> List[str]:
        """Generate summary recommendations based on forecast"""
        recommendations = []
        
        if favorable_days >= total_days * 0.7:
            recommendations.append("Excellent weather conditions expected - ideal for field operations")
        elif favorable_days >= total_days * 0.5:
            recommendations.append("Generally favorable conditions - plan field operations accordingly")
        else:
            recommendations.append("Challenging weather conditions expected - exercise caution")
        
        if extreme_heat_days > 0:
            recommendations.append(f"Heat wave alert for {extreme_heat_days} days - ensure irrigation and heat protection")
        
        if heavy_rain_days > 0:
            recommendations.append(f"Heavy rainfall expected on {heavy_rain_days} days - avoid field operations and ensure drainage")
        
        return recommendations

    def _generate_fertilizer_recommendations(self, current_weather: Dict, forecast_data: List[Dict], 
                                           crop_type: str, current_analysis: Dict) -> Dict:
        """Generate fertilizer timing and application recommendations based on weather"""
        recommendations = {
            'immediate_actions': [],
            'scheduled_actions': [],
            'weather_adjustments': [],
            'risk_factors': []
        }
        
        current_rainfall = current_weather.get('rainfall', 0)
        current_temp = current_weather.get('temperature', 25)
        wind_speed = current_weather.get('wind_speed', 5)
        
        # Immediate actions
        if current_rainfall > 30:
            recommendations['immediate_actions'].append({
                'action': 'postpone_fertilizer_application',
                'reason': 'Heavy rainfall - risk of fertilizer runoff',
                'suggested_timing': 'Wait 2-3 days after rainfall stops'
            })
        elif wind_speed > 15:
            recommendations['immediate_actions'].append({
                'action': 'avoid_foliar_application',
                'reason': 'High wind speed - risk of spray drift',
                'alternative': 'Use soil application or granular fertilizers'
            })
        elif 20 <= current_temp <= 30 and current_rainfall < 10:
            recommendations['immediate_actions'].append({
                'action': 'favorable_for_fertilizer',
                'reason': 'Optimal conditions for fertilizer application',
                'recommended_fertilizers': self._get_recommended_fertilizers(crop_type)
            })
        
        # Scheduled actions based on forecast
        forecast_rainfall = sum(day.get('rainfall', 0) for day in forecast_data[:3])
        if forecast_rainfall < 5 and current_temp > 25:
            recommendations['scheduled_actions'].append({
                'action': 'schedule_fertilizer_application',
                'timing': 'Next 48 hours',
                'reason': 'Dry conditions forecasted - ideal for fertilizer application'
            })
        
        # Weather adjustments
        if current_temp > 35:
            recommendations['weather_adjustments'].append({
                'adjustment': 'increase_irrigation_with_fertilizer',
                'reason': 'High temperature increases fertilizer requirement',
                'adjustment_factor': 1.1
            })
        
        if current_analysis.get('stress_factors'):
            recommendations['risk_factors'].append({
                'risk': 'weather_stress',
                'impact': 'reduced_fertilizer_efficiency',
                'mitigation': 'Apply fertilizers during favorable weather windows'
            })
        
        return recommendations

    def _get_recommended_fertilizers(self, crop_type: str) -> List[str]:
        """Get crop-specific fertilizer recommendations"""
        fertilizer_map = {
            'rice': ['Urea', 'DAP', 'MOP'],
            'wheat': ['Urea', 'DAP', 'SSP'],
            'corn': ['Urea', 'DAP', 'MOP'],
            'tomato': ['Urea', 'DAP', 'MOP', 'Complex NPK'],
            'cotton': ['Urea', 'DAP', 'MOP', 'Complex NPK']
        }
        return fertilizer_map.get(crop_type, ['Urea', 'DAP', 'MOP'])

    def _generate_irrigation_recommendations(self, current_weather: Dict, forecast_data: List[Dict], 
                                           crop_type: str, field_area_acres: float) -> Dict:
        """Generate irrigation recommendations based on weather conditions"""
        recommendations = {
            'immediate_action': None,
            'schedule': [],
            'water_requirement_mm': 0,
            'priority': 'low',
            'notes': []
        }
        
        current_temp = current_weather.get('temperature', 25)
        current_humidity = current_weather.get('humidity', 60)
        current_rainfall = current_weather.get('rainfall', 0)
        
        # Calculate water requirement
        base_requirement = 5  # mm per day base requirement
        
        # Adjust based on temperature
        if current_temp > 35:
            temp_factor = 1.5
            recommendations['priority'] = 'high'
            recommendations['notes'].append('High temperature increases water requirement')
        elif current_temp < 20:
            temp_factor = 0.7
        else:
            temp_factor = 1.0
        
        # Adjust based on humidity
        if current_humidity < 40:
            humidity_factor = 1.3
            recommendations['priority'] = 'medium'
        elif current_humidity > 80:
            humidity_factor = 0.9
        else:
            humidity_factor = 1.0
        
        # Calculate daily requirement
        daily_requirement = base_requirement * temp_factor * humidity_factor
        
        # Check recent rainfall
        if current_rainfall > 20:
            recommendations['immediate_action'] = 'no_irrigation'
            recommendations['notes'].append('Recent rainfall provides adequate moisture')
        elif current_rainfall < 5 and daily_requirement > 6:
            recommendations['immediate_action'] = 'irrigate_immediately'
            recommendations['water_requirement_mm'] = daily_requirement * field_area_acres
            recommendations['priority'] = 'high'
        else:
            recommendations['immediate_action'] = 'monitor'
            recommendations['water_requirement_mm'] = daily_requirement * field_area_acres
        
        # Check forecast
        forecast_rainfall = sum(day.get('rainfall', 0) for day in forecast_data[:3])
        if forecast_rainfall < 10 and recommendations['priority'] != 'high':
            recommendations['schedule'].append({
                'day': 'Tomorrow',
                'amount_mm': daily_requirement,
                'reason': 'Dry conditions expected'
            })
        
        return recommendations

    def _generate_pest_disease_alerts(self, current_weather: Dict, forecast_data: List[Dict], 
                                    crop_type: str) -> Dict:
        """Generate pest and disease alerts based on weather conditions"""
        alerts = {
            'high_risk_pests': [],
            'high_risk_diseases': [],
            'preventive_measures': [],
            'monitoring_advisory': []
        }
        
        current_temp = current_weather.get('temperature', 25)
        current_humidity = current_weather.get('humidity', 60)
        current_rainfall = current_weather.get('rainfall', 0)
        
        # Disease risk assessment
        if current_humidity > 85 and 20 <= current_temp <= 30:
            alerts['high_risk_diseases'].extend([
                'Blast disease (rice)',
                'Leaf spot diseases',
                'Fungal infections'
            ])
            alerts['preventive_measures'].append('Apply preventive fungicides')
        
        if current_rainfall > 20 and current_temp >= 25:
            alerts['high_risk_diseases'].append('Bacterial leaf blight')
            alerts['preventive_measures'].append('Monitor for bacterial symptoms')
        
        # Pest risk assessment
        if current_temp > 30:
            alerts['high_risk_pests'].extend([
                'Brown plant hopper',
                'Leaf folder',
                'Sucking pests'
            ])
        
        if current_temp >= 25 and current_humidity >= 70:
            alerts['high_risk_pests'].append('Stem borer')
        
        # Forecast-based alerts
        for day in forecast_data[:3]:
            day_temp = day.get('temperature', 25)
            day_humidity = day.get('humidity', 60)
            day_rainfall = day.get('rainfall', 0)
            
            if day_humidity > 90 and day_temp >= 25:
                alerts['monitoring_advisory'].append({
                    'date': day.get('date'),
                    'concern': 'Very high disease risk',
                    'action': 'Intensive monitoring required'
                })
        
        return alerts

    def _assess_field_operations(self, current_weather: Dict, forecast_data: List[Dict]) -> Dict:
        """Assess suitability for various field operations"""
        operations = {
            'fertilizer_application': self._assess_fertilizer_application(current_weather, forecast_data),
            'pesticide_application': self._assess_pesticide_application(current_weather, forecast_data),
            'irrigation': self._assess_irrigation_need(current_weather, forecast_data),
            'harvesting': self._assess_harvesting_conditions(current_weather, forecast_data),
            'sowing': self._assess_sowing_conditions(current_weather, forecast_data),
            'intercultivation': self._assess_intercultivation_conditions(current_weather, forecast_data)
        }
        
        return operations

    def _assess_fertilizer_application(self, current_weather: Dict, forecast_data: List[Dict]) -> Dict:
        """Assess conditions for fertilizer application"""
        current_rainfall = current_weather.get('rainfall', 0)
        wind_speed = current_weather.get('wind_speed', 5)
        temp = current_weather.get('temperature', 25)
        
        if current_rainfall > 10 or wind_speed > 15:
            return {'suitability': 'poor', 'reason': 'Unfavorable weather conditions'}
        elif 20 <= temp <= 32 and current_rainfall < 5:
            return {'suitability': 'excellent', 'reason': 'Optimal conditions'}
        else:
            return {'suitability': 'moderate', 'reason': 'Acceptable conditions'}

    def _assess_pesticide_application(self, current_weather: Dict, forecast_data: List[Dict]) -> Dict:
        """Assess conditions for pesticide application"""
        wind_speed = current_weather.get('wind_speed', 5)
        humidity = current_weather.get('humidity', 60)
        forecast_rainfall = sum(day.get('rainfall', 0) for day in forecast_data[:2])
        
        if wind_speed > 10 or humidity > 90 or forecast_rainfall > 10:
            return {'suitability': 'poor', 'reason': 'High risk of drift or wash-off'}
        elif wind_speed < 5 and 50 <= humidity <= 80:
            return {'suitability': 'good', 'reason': 'Favorable conditions'}
        else:
            return {'suitability': 'moderate', 'reason': 'Acceptable with precautions'}

    def _assess_irrigation_need(self, current_weather: Dict, forecast_data: List[Dict]) -> Dict:
        """Assess irrigation requirements"""
        temp = current_weather.get('temperature', 25)
        humidity = current_weather.get('humidity', 60)
        rainfall = current_weather.get('rainfall', 0)
        forecast_rainfall = sum(day.get('rainfall', 0) for day in forecast_data[:3])
        
        if rainfall > 20 or forecast_rainfall > 30:
            return {'need': 'low', 'reason': 'Adequate rainfall'}
        elif temp > 32 and humidity < 50:
            return {'need': 'high', 'reason': 'High evapotranspiration'}
        else:
            return {'need': 'moderate', 'reason': 'Normal conditions'}

    def _assess_harvesting_conditions(self, current_weather: Dict, forecast_data: List[Dict]) -> Dict:
        """Assess conditions for harvesting"""
        rainfall = current_weather.get('rainfall', 0)
        humidity = current_weather.get('humidity', 60)
        forecast_rainfall = sum(day.get('rainfall', 0) for day in forecast_data[:2])
        
        if rainfall > 5 or humidity > 85 or forecast_rainfall > 20:
            return {'suitability': 'poor', 'reason': 'Moisture conditions unfavorable'}
        else:
            return {'suitability': 'good', 'reason': 'Favorable harvesting conditions'}

    def _assess_sowing_conditions(self, current_weather: Dict, forecast_data: List[Dict]) -> Dict:
        """Assess conditions for sowing"""
        temp = current_weather.get('temperature', 25)
        rainfall = current_weather.get('rainfall', 0)
        forecast_rainfall = sum(day.get('rainfall', 0) for day in forecast_data[:3])
        
        if temp < 15 or temp > 35:
            return {'suitability': 'poor', 'reason': 'Temperature outside optimal range'}
        elif rainfall > 50 or forecast_rainfall > 80:
            return {'suitability': 'poor', 'reason': 'Excessive moisture'}
        else:
            return {'suitability': 'good', 'reason': 'Favorable conditions'}

    def _assess_intercultivation_conditions(self, current_weather: Dict, forecast_data: List[Dict]) -> Dict:
        """Assess conditions for intercultivation"""
        rainfall = current_weather.get('rainfall', 0)
        wind_speed = current_weather.get('wind_speed', 5)
        
        if rainfall > 10 or wind_speed > 15:
            return {'suitability': 'poor', 'reason': 'Unfavorable weather'}
        else:
            return {'suitability': 'good', 'reason': 'Favorable conditions'}

    def _generate_crop_stage_recommendations(self, current_weather: Dict, forecast_data: List[Dict], 
                                           crop_type: str) -> Dict:
        """Generate crop stage specific recommendations"""
        # This would typically use crop calendar and current date
        # For now, provide general recommendations based on weather
        
        recommendations = {
            'current_stage_advice': [],
            'upcoming_stage_preparation': [],
            'weather_sensitive_operations': []
        }
        
        temp = current_weather.get('temperature', 25)
        humidity = current_weather.get('humidity', 60)
        rainfall = current_weather.get('rainfall', 0)
        
        # General advice based on conditions
        if temp > 32:
            recommendations['current_stage_advice'].append({
                'advice': 'increase_monitoring',
                'reason': 'High temperature stress - monitor crop health closely'
            })
        
        if humidity > 85:
            recommendations['current_stage_advice'].append({
                'advice': 'disease_monitoring',
                'reason': 'High humidity - increased disease risk'
            })
        
        # Weather-sensitive operations
        if rainfall < 5 and temp > 30:
            recommendations['weather_sensitive_operations'].append({
                'operation': 'nutrient_application',
                'timing': 'immediate',
                'reason': 'Dry conditions favor nutrient uptake'
            })
        
        return recommendations

    def _assess_weather_risks(self, current_weather: Dict, forecast_data: List[Dict], crop_type: str) -> Dict:
        """Assess weather-related risks"""
        risks = {
            'overall_risk_level': 'low',
            'immediate_risks': [],
            'forecast_risks': [],
            'mitigation_strategies': []
        }
        
        current_temp = current_weather.get('temperature', 25)
        current_humidity = current_weather.get('humidity', 60)
        current_rainfall = current_weather.get('rainfall', 0)
        
        # Immediate risks
        if current_temp > 38:
            risks['immediate_risks'].append({
                'risk': 'extreme_heat',
                'severity': 'high',
                'impact': 'Crop stress, yield reduction'
            })
        
        if current_rainfall > 50:
            risks['immediate_risks'].append({
                'risk': 'waterlogging',
                'severity': 'medium',
                'impact': 'Root damage, nutrient leaching'
            })
        
        # Forecast risks
        extreme_heat_days = len([day for day in forecast_data if day.get('temperature', 25) > 38])
        heavy_rain_days = len([day for day in forecast_data if day.get('rainfall', 0) > 50])
        
        if extreme_heat_days > 0:
            risks['forecast_risks'].append({
                'risk': 'heat_wave',
                'days_affected': extreme_heat_days,
                'severity': 'high' if extreme_heat_days > 2 else 'medium'
            })
        
        if heavy_rain_days > 0:
            risks['forecast_risks'].append({
                'risk': 'heavy_rainfall',
                'days_affected': heavy_rain_days,
                'severity': 'high' if heavy_rain_days > 2 else 'medium'
            })
        
        # Calculate overall risk
        total_risks = len(risks['immediate_risks']) + len(risks['forecast_risks'])
        if total_risks == 0:
            risks['overall_risk_level'] = 'low'
        elif total_risks <= 2:
            risks['overall_risk_level'] = 'medium'
        else:
            risks['overall_risk_level'] = 'high'
        
        # Mitigation strategies
        if risks['overall_risk_level'] != 'low':
            risks['mitigation_strategies'].extend([
                'Increase monitoring frequency',
                'Prepare protective measures',
                'Adjust field operations schedule',
                'Ensure adequate irrigation during stress periods'
            ])
        
        return risks

    def _generate_overall_advisory(self, current_analysis: Dict, forecast_analysis: Dict, 
                                 risk_assessment: Dict) -> List[str]:
        """Generate overall advisory summary"""
        advisory = []
        
        # Current conditions summary
        suitability = current_analysis.get('overall_suitability', 'good')
        if suitability == 'excellent':
            advisory.append("Current weather conditions are excellent for crop growth")
        elif suitability == 'good':
            advisory.append("Current weather conditions are favorable for crop growth")
        else:
            advisory.append("Current weather conditions are challenging - monitor crops closely")
        
        # Risk-based advisory
        risk_level = risk_assessment.get('overall_risk_level', 'low')
        if risk_level == 'high':
            advisory.append("High weather risk detected - implement protective measures immediately")
        elif risk_level == 'medium':
            advisory.append("Moderate weather risk - increase monitoring and be prepared")
        
        # Forecast-based advisory
        if forecast_analysis.get('recommendation_summary'):
            advisory.extend(forecast_analysis['recommendation_summary'][:2])  # Top 2 recommendations
        
        return advisory

# Convenience function for integration
def get_weather_recommendations(crop_type: str, current_weather: Dict, 
                               forecast_data: List[Dict], field_area_acres: float = 1.0) -> Dict:
    """
    Get weather-based agricultural recommendations
    
    Args:
        crop_type: Type of crop
        current_weather: Current weather data dictionary
        forecast_data: List of forecast data dictionaries
        field_area_acres: Field area in acres
        
    Returns:
        Dictionary with comprehensive weather recommendations
    """
    recommender = WeatherBasedRecommender()
    return recommender.generate_weather_recommendations(
        crop_type=crop_type,
        current_weather=current_weather,
        forecast_data=forecast_data,
        field_area_acres=field_area_acres
    )
