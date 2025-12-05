"""
AI Model for Fertilizer Recommendation
Ensemble: Random Forest + XGBoost + LightGBM
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from xgboost import XGBRegressor
from lightgbm import LGBMRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import mean_squared_error, r2_score
import joblib
from typing import Dict, Tuple, List, Optional
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class FertilizerRecommender:
    def __init__(self, model_path: str = None):
        self.models = {
            'nitrogen': None,
            'phosphorus': None,
            'potassium': None
        }
        self.scalers = {}
        self.feature_columns = [
            'soil_nitrogen', 'soil_phosphorus', 'soil_potassium',
            'ph', 'ec', 'organic_carbon',
            'iron', 'manganese', 'zinc', 'boron',
            'temperature', 'rainfall', 'humidity',
            'ndvi', 'fertility_index',
            'crop_encoded', 'zone_encoded', 'season_encoded',
            'crop_stage_encoded', 'area_acres'
        ]
        
        # Crop encoding
        self.crop_encoding = {}
        self.zone_encoding = {}
        self.season_encoding = {'Rabi': 0, 'Kharif': 1}
        self.stage_encoding = {'germination': 0, 'vegetative': 1, 'flowering': 2, 'maturity': 3}
        
        if model_path:
            try:
                self.load_model(model_path)
            except (FileNotFoundError, KeyError, Exception) as e:
                logger.warning(f"Model file not found or corrupted at {model_path}. Using fallback recommendations. Error: {str(e)}")
                self.models = None  # Indicate models are not loaded
    
    def build_ensemble(self) -> Dict:
        """Build ensemble model for each nutrient"""
        ensemble = {}
        
        for nutrient in ['nitrogen', 'phosphorus', 'potassium']:
            ensemble[nutrient] = {
                'rf': RandomForestRegressor(
                    n_estimators=200,
                    max_depth=15,
                    min_samples_split=5,
                    random_state=42,
                    n_jobs=-1
                ),
                'xgb': XGBRegressor(
                    n_estimators=200,
                    max_depth=8,
                    learning_rate=0.05,
                    random_state=42,
                    n_jobs=-1
                ),
                'lgbm': LGBMRegressor(
                    n_estimators=200,
                    max_depth=8,
                    learning_rate=0.05,
                    random_state=42,
                    n_jobs=-1
                )
            }
        
        return ensemble
    
    def encode_categorical_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Encode categorical features"""
        data = data.copy()
        
        # Encode crops
        if 'crop_name' in data.columns:
            if not self.crop_encoding:
                unique_crops = data['crop_name'].unique()
                self.crop_encoding = {crop: idx for idx, crop in enumerate(unique_crops)}
            data['crop_encoded'] = data['crop_name'].map(self.crop_encoding)
        
        # Encode zones
        if 'agro_climatic_zone' in data.columns:
            if not self.zone_encoding:
                unique_zones = data['agro_climatic_zone'].unique()
                self.zone_encoding = {zone: idx for idx, zone in enumerate(unique_zones)}
            data['zone_encoded'] = data['agro_climatic_zone'].map(self.zone_encoding)
        
        # Encode season
        if 'season' in data.columns:
            data['season_encoded'] = data['season'].map(self.season_encoding)
        
        # Encode crop stage
        if 'crop_stage' in data.columns:
            data['crop_stage_encoded'] = data['crop_stage'].map(self.stage_encoding)
        
        return data
    
    def train(self, X_train: pd.DataFrame, y_train: pd.DataFrame, validation_split: float = 0.2):
        """Train ensemble models"""
        logger.info("Training fertilizer recommendation models...")
        
        # Encode categorical features
        X_train = self.encode_categorical_features(X_train)
        
        # Split for validation
        X_train_split, X_val_split, y_train_split, y_val_split = train_test_split(
            X_train, y_train, test_size=validation_split, random_state=42
        )
        
        # Standardize features
        for nutrient in ['nitrogen', 'phosphorus', 'potassium']:
            scaler = StandardScaler()
            X_train_scaled = scaler.fit_transform(X_train_split[self.feature_columns])
            self.scalers[nutrient] = scaler
            
            # Train ensemble
            ensemble = self.build_ensemble()
            for model_name, model in ensemble[nutrient].items():
                logger.info(f"Training {nutrient} {model_name} model...")
                model.fit(X_train_scaled, y_train_split[f'{nutrogen}_recommendation'])
                
                # Validate
                X_val_scaled = scaler.transform(X_val_split[self.feature_columns])
                y_pred = model.predict(X_val_scaled)
                mse = mean_squared_error(y_val_split[f'{nutrient}_recommendation'], y_pred)
                r2 = r2_score(y_val_split[f'{nutrient}_recommendation'], y_pred)
                logger.info(f"{nutrient} {model_name} - MSE: {mse:.4f}, R2: {r2:.4f}")
            
            self.models[nutrient] = ensemble[nutrient]
        
        logger.info("Training completed")
    
    def recommend(self, features: Dict) -> Dict:
        """
        Generate fertilizer recommendations
        
        Args:
            features: Dict containing soil, weather, satellite, and crop data
        
        Returns:
            Dict with N, P, K recommendations in kg/acre
        """
        # If models are not loaded, use fallback recommendations
        if self.models is None:
            return self._fallback_recommendations(features)
        
        # Prepare feature vector
        feature_vector = self._prepare_features(features)
        
        recommendations = {}
        
        for nutrient in ['nitrogen', 'phosphorus', 'potassium']:
            if self.models[nutrient] is None:
                raise ValueError(f"Model for {nutrient} not loaded")
            
            # Scale features
            X_scaled = self.scalers[nutrient].transform([feature_vector])
            
            # Get predictions from ensemble
            predictions = []
            for model in self.models[nutrient].values():
                pred = model.predict(X_scaled)[0]
                predictions.append(pred)
            
            # Average ensemble predictions
            recommendations[nutrient] = np.mean(predictions)
        
        # Apply constraints and adjustments
        recommendations = self._apply_constraints(recommendations, features)
        
        return recommendations
    
    def _fallback_recommendations(self, features: Dict) -> Dict:
        """Fallback recommendations when models are not available"""
        # Basic rule-based recommendations
        soil_n = features.get('soil_nitrogen', 0)
        soil_p = features.get('soil_phosphorus', 0) 
        soil_k = features.get('soil_potassium', 0)
        
        # Standard recommendations for AP soils (kg/acre)
        recommendations = {
            'nitrogen': max(0, 60 - soil_n),
            'phosphorus': max(0, 40 - soil_p),
            'potassium': max(0, 30 - soil_k)
        }
        
        # Adjust based on crop
        crop = features.get('crop_name', '').lower()
        if 'paddy' in crop or 'rice' in crop:
            recommendations['nitrogen'] = 80
            recommendations['phosphorus'] = 40
            recommendations['potassium'] = 30
        elif 'cotton' in crop:
            recommendations['nitrogen'] = 60
            recommendations['phosphorus'] = 30
            recommendations['potassium'] = 30
        elif 'chilli' in crop or 'pepper' in crop:
            recommendations['nitrogen'] = 50
            recommendations['phosphorus'] = 40
            recommendations['potassium'] = 30
        
        return self._apply_constraints(recommendations, features)
    
    def _prepare_features(self, features: Dict) -> list:
        """Prepare feature vector from input dict"""
        feature_vector = [
            features.get('soil_nitrogen', 0),
            features.get('soil_phosphorus', 0),
            features.get('soil_potassium', 0),
            features.get('ph', 7.0),
            features.get('ec', 0.5),
            features.get('organic_carbon', 0.5),
            features.get('iron', 5.0),
            features.get('manganese', 5.0),
            features.get('zinc', 1.0),
            features.get('boron', 0.5),
            features.get('temperature', 25.0),
            features.get('rainfall', 50.0),
            features.get('humidity', 60.0),
            features.get('ndvi', 0.5),
            features.get('fertility_index', 50.0),
            self.crop_encoding.get(features.get('crop_name'), 0),
            self.zone_encoding.get(features.get('agro_climatic_zone'), 0),
            self.season_encoding.get(features.get('season', 'Rabi'), 0),
            self.stage_encoding.get(features.get('crop_stage', 'vegetative'), 0),
            features.get('area_acres', 1.0)
        ]
        return feature_vector
    
    def _apply_constraints(self, recommendations: Dict, features: Dict) -> Dict:
        """Apply agronomic constraints and adjustments"""
        # Adjust based on crop stage
        crop_stage = features.get('crop_stage', 'vegetative')
        
        if crop_stage == 'germination':
            # Lower nitrogen, higher phosphorus for root development
            recommendations['nitrogen'] *= 0.7
            recommendations['phosphorus'] *= 1.2
        elif crop_stage == 'flowering':
            # Higher potassium for flowering
            recommendations['potassium'] *= 1.3
        elif crop_stage == 'maturity':
            # Reduce all nutrients
            for k in recommendations:
                recommendations[k] *= 0.5
        
        # Adjust based on soil pH
        ph = features.get('ph', 7.0)
        if ph < 6.0:
            # Acidic soil - increase phosphorus efficiency
            recommendations['phosphorus'] *= 1.1
        elif ph > 8.0:
            # Alkaline soil - reduce phosphorus efficiency
            recommendations['phosphorus'] *= 0.9
        
        # Adjust based on organic carbon
        organic_carbon = features.get('organic_carbon', 0.5)
        if organic_carbon > 1.0:
            # High organic matter - reduce nitrogen requirement
            recommendations['nitrogen'] *= 0.9
        
        # Ensure non-negative and reasonable ranges
        for nutrient in recommendations:
            recommendations[nutrient] = max(0, min(recommendations[nutrient], 200))
        
        return recommendations
    
    def predict_with_confidence(self, features: Dict) -> Dict[str, Dict]:
        """Predict with confidence intervals"""
        feature_vector = self._prepare_features(features)
        
        results = {}
        
        for nutrient in ['nitrogen', 'phosphorus', 'potassium']:
            if self.models[nutrient] is None:
                raise ValueError(f"Model for {nutrient} not loaded")
            
            # Scale features
            X_scaled = self.scalers[nutrient].transform([feature_vector])
            
            # Get predictions from ensemble
            predictions = []
            for model in self.models[nutrient].values():
                pred = model.predict(X_scaled)[0]
                predictions.append(pred)
            
            # Calculate statistics
            mean_pred = np.mean(predictions)
            std_pred = np.std(predictions)
            
            results[nutrient] = {
                'prediction': mean_pred,
                'confidence_interval': (max(0, mean_pred - 2*std_pred), mean_pred + 2*std_pred),
                'std_error': std_pred,
                'ensemble_predictions': predictions
            }
        
        # Apply constraints
        for nutrient in results:
            results[nutrient]['prediction'] = self._apply_constraints(
                {nutrient: results[nutrient]['prediction']}, features
            )[nutrient]
        
        return results
    
    def get_feature_importance(self, nutrient: str) -> Dict[str, float]:
        """Get feature importance for a specific nutrient model"""
        if nutrient not in self.models or self.models[nutrient] is None:
            raise ValueError(f"Model for {nutrient} not loaded")
        
        # Get feature importances from all models
        importances = {}
        for model_name, model in self.models[nutrient].items():
            if hasattr(model, 'feature_importances_'):
                for i, importance in enumerate(model.feature_importances_):
                    feature_name = self.feature_columns[i]
                    if feature_name not in importances:
                        importances[feature_name] = []
                    importances[feature_name].append(importance)
        
        # Average importances
        avg_importances = {}
        for feature, values in importances.items():
            avg_importances[feature] = np.mean(values)
        
        return avg_importances
    
    def save_model(self, path: str):
        """Save trained models"""
        model_data = {
            'models': self.models,
            'scalers': self.scalers,
            'feature_columns': self.feature_columns,
            'crop_encoding': self.crop_encoding,
            'zone_encoding': self.zone_encoding,
            'season_encoding': self.season_encoding,
            'stage_encoding': self.stage_encoding,
            'metadata': {
                'training_date': datetime.now().isoformat(),
                'version': '1.0'
            }
        }
        joblib.dump(model_data, path)
        logger.info(f"Model saved to {path}")
    
    def load_model(self, path: str):
        """Load trained models"""
        data = joblib.load(path)
        self.models = data['models']
        self.scalers = data['scalers']
        self.feature_columns = data['feature_columns']
        self.crop_encoding = data['crop_encoding']
        self.zone_encoding = data['zone_encoding']
        self.season_encoding = data['season_encoding']
        self.stage_encoding = data['stage_encoding']
        logger.info(f"Model loaded from {path}")
    
    def validate_model(self, X_test: pd.DataFrame, y_test: pd.DataFrame) -> Dict:
        """Validate model performance"""
        X_test = self.encode_categorical_features(X_test)
        
        results = {}
        
        for nutrient in ['nitrogen', 'phosphorus', 'potassium']:
            if nutrient not in self.models or self.models[nutrient] is None:
                continue
            
            X_scaled = self.scalers[nutrient].transform(X_test[self.feature_columns])
            y_true = y_test[f'{nutrient}_recommendation']
            
            # Get ensemble predictions
            predictions = []
            for model in self.models[nutrient].values():
                y_pred = model.predict(X_scaled)
                predictions.append(y_pred)
            
            # Average predictions
            y_pred_avg = np.mean(predictions, axis=0)
            
            # Calculate metrics
            mse = mean_squared_error(y_true, y_pred_avg)
            r2 = r2_score(y_true, y_pred_avg)
            rmse = np.sqrt(mse)
            mae = np.mean(np.abs(y_true - y_pred_avg))
            
            results[nutrient] = {
                'mse': mse,
                'r2': r2,
                'rmse': rmse,
                'mae': mae
            }
        
        return results
