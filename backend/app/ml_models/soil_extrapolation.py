"""
Soil Data Extrapolation using Spatial Interpolation and Machine Learning
Uses kriging, Gaussian Process Regression, and satellite data integration
"""
import numpy as np
import pandas as pd
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import RBF, Matern, WhiteKernel, ConstantKernel
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
import joblib
from typing import Dict, List, Tuple, Optional
import logging
from datetime import datetime
# Try to import geospatial libraries, use fallback if not available
try:
    import geopandas as gpd
    from shapely.geometry import Point
    from scipy.spatial.distance import cdist
    from scipy.interpolate import griddata
    GEOSPATIAL_AVAILABLE = True
except ImportError:
    GEOSPATIAL_AVAILABLE = False
    logging.warning("Geospatial libraries not available. Using fallback methods.")

logger = logging.getLogger(__name__)


class SoilExtrapolationModel:
    def __init__(self, model_path: str = None):
        self.models = {
            'nitrogen': None,
            'phosphorus': None,
            'potassium': None,
            'ph': None,
            'organic_carbon': None
        }
        self.scalers = {}
        self.gp_models = {}
        self.kriging_models = {}
        
        # Feature columns for ML extrapolation
        self.feature_columns = [
            'latitude', 'longitude', 'elevation', 'slope', 'aspect',
            'ndvi', 'ndwi', 'evi', 'lai', 'soil_moisture',
            'rainfall', 'temperature', 'humidity',
            'land_cover_class', 'soil_type_encoded',
            'proximity_to_water', 'proximity_to_urban'
        ]
        
        # Land cover encoding
        self.land_cover_encoding = {}
        self.soil_type_encoding = {}
        
        if model_path:
            try:
                self.load_model(model_path)
            except (OSError, IOError):
                logger.warning(f"Model file not found at {model_path}. Using fallback predictions.")
                self.models = {key: None for key in self.models}
    
    def build_gaussian_process_model(self, kernel_type: str = 'rbf') -> GaussianProcessRegressor:
        """Build Gaussian Process model for spatial interpolation"""
        if kernel_type == 'rbf':
            kernel = ConstantKernel(1.0) * RBF(length_scale=1.0) + WhiteKernel(noise_level=0.1)
        elif kernel_type == 'matern':
            kernel = ConstantKernel(1.0) * Matern(length_scale=1.0, nu=1.5) + WhiteKernel(noise_level=0.1)
        else:
            kernel = ConstantKernel(1.0) * RBF(length_scale=1.0) + WhiteKernel(noise_level=0.1)
        
        gp = GaussianProcessRegressor(
            kernel=kernel,
            n_restarts_optimizer=10,
            alpha=0.1,
            normalize_y=True
        )
        
        return gp
    
    def build_random_forest_model(self) -> RandomForestRegressor:
        """Build Random Forest model for feature-based extrapolation"""
        rf = RandomForestRegressor(
            n_estimators=200,
            max_depth=20,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1
        )
        
        return rf
    
    def encode_categorical_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Encode categorical features"""
        data = data.copy()
        
        # Encode land cover
        if 'land_cover_class' in data.columns:
            if not self.land_cover_encoding:
                unique_classes = data['land_cover_class'].unique()
                self.land_cover_encoding = {cls: idx for idx, cls in enumerate(unique_classes)}
            data['land_cover_class_encoded'] = data['land_cover_class'].map(self.land_cover_encoding)
        
        # Encode soil types
        if 'soil_type' in data.columns:
            if not self.soil_type_encoding:
                unique_types = data['soil_type'].unique()
                self.soil_type_encoding = {soil: idx for idx, soil in enumerate(unique_types)}
            data['soil_type_encoded'] = data['soil_type'].map(self.soil_type_encoding)
        
        return data
    
    def train(self, soil_data: pd.DataFrame, satellite_data: pd.DataFrame = None):
        """
        Train extrapolation models
        
        Args:
            soil_data: DataFrame with soil health card data including coordinates
            satellite_data: DataFrame with satellite-derived features
        """
        logger.info("Training soil extrapolation models...")
        
        # Merge soil and satellite data if provided
        if satellite_data is not None:
            # Merge based on location and date
            merged_data = self._merge_soil_satellite_data(soil_data, satellite_data)
        else:
            merged_data = soil_data.copy()
        
        # Encode categorical features
        merged_data = self.encode_categorical_features(merged_data)
        
        # Extract coordinates
        coordinates = merged_data[['latitude', 'longitude']].values
        
        # Train models for each soil property
        for property_name in ['nitrogen', 'phosphorus', 'potassium', 'ph', 'organic_carbon']:
            if f'{property_name}_n' in merged_data.columns:
                target = merged_data[f'{property_name}_n'].values
            elif f'{property_name}' in merged_data.columns:
                target = merged_data[property_name].values
            else:
                logger.warning(f"Target column for {property_name} not found")
                continue
            
            # Remove rows with missing target
            valid_mask = ~np.isnan(target)
            if not np.any(valid_mask):
                logger.warning(f"No valid data for {property_name}")
                continue
            
            coords_valid = coordinates[valid_mask]
            target_valid = target[valid_mask]
            
            # Train Gaussian Process for spatial interpolation
            logger.info(f"Training GP model for {property_name}...")
            gp_model = self.build_gaussian_process_model()
            gp_model.fit(coords_valid, target_valid)
            self.gp_models[property_name] = gp_model
            
            # Train Random Forest with features
            if satellite_data is not None:
                feature_data = merged_data.loc[valid_mask, self.feature_columns]
                
                # Remove rows with missing features
                feature_mask = feature_data.notna().all(axis=1)
                if np.any(feature_mask):
                    features_valid = feature_data[feature_mask]
                    target_rf = target_valid[feature_mask]
                    
                    # Split data
                    X_train, X_test, y_train, y_test = train_test_split(
                        features_valid, target_rf, test_size=0.2, random_state=42
                    )
                    
                    # Scale features
                    scaler = StandardScaler()
                    X_train_scaled = scaler.fit_transform(X_train)
                    self.scalers[property_name] = scaler
                    
                    # Train Random Forest
                    logger.info(f"Training RF model for {property_name}...")
                    rf_model = self.build_random_forest_model()
                    rf_model.fit(X_train_scaled, y_train)
                    
                    # Validate
                    X_test_scaled = scaler.transform(X_test)
                    y_pred = rf_model.predict(X_test_scaled)
                    r2 = r2_score(y_test, y_pred)
                    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
                    
                    logger.info(f"{property_name} RF - R2: {r2:.4f}, RMSE: {rmse:.4f}")
                    
                    self.models[property_name] = rf_model
        
        logger.info("Training completed")
    
    def _merge_soil_satellite_data(self, soil_data: pd.DataFrame, satellite_data: pd.DataFrame) -> pd.DataFrame:
        """Merge soil health card data with satellite data"""
        # This is a simplified merge - in practice, you'd need more sophisticated spatiotemporal matching
        merged = soil_data.copy()
        
        # For each soil sample, find nearest satellite observation
        for idx, soil_row in soil_data.iterrows():
            soil_point = Point(soil_row['longitude'], soil_row['latitude'])
            soil_date = soil_row.get('test_date')
            
            # Find nearest satellite observation (simplified)
            min_distance = float('inf')
            nearest_satellite = None
            
            for _, sat_row in satellite_data.iterrows():
                sat_point = Point(sat_row['longitude'], sat_row['latitude'])
                distance = soil_point.distance(sat_point)
                
                if distance < min_distance:
                    min_distance = distance
                    nearest_satellite = sat_row
            
            # Merge satellite features
            if nearest_satellite is not None and min_distance < 0.01:  # Within ~1km
                for col in self.feature_columns:
                    if col in nearest_satellite:
                        merged.loc[idx, col] = nearest_satellite[col]
        
        return merged
    
    def extrapolate_to_location(self, latitude: float, longitude: float, 
                                 features: Dict = None, method: str = 'ensemble') -> Dict:
        """
        Extrapolate soil properties to a new location
        
        Args:
            latitude: Latitude of target location
            longitude: Longitude of target location
            features: Dictionary of satellite-derived features
            method: 'gp', 'rf', or 'ensemble'
        
        Returns:
            Dictionary with extrapolated soil properties
        """
        # If no models trained, use fallback
        if not any(self.models.values()) and not any(self.gp_models.values()):
            return self._fallback_extrapolation(latitude, longitude)
        
        extrapolated = {}
        
        for property_name in ['nitrogen', 'phosphorus', 'potassium', 'ph', 'organic_carbon']:
            predictions = []
            
            # Gaussian Process prediction
            if property_name in self.gp_models:
                try:
                    gp_model = self.gp_models[property_name]
                    coords = np.array([[latitude, longitude]])
                    gp_pred, gp_std = gp_model.predict(coords, return_std=True)
                    predictions.append(gp_pred[0])
                except Exception as e:
                    logger.warning(f"GP prediction error for {property_name}: {str(e)}")
            
            # Random Forest prediction (if features available)
            if features and property_name in self.models:
                try:
                    rf_model = self.models[property_name]
                    scaler = self.scalers.get(property_name)
                    
                    feature_vector = self._prepare_feature_vector(latitude, longitude, features)
                    if feature_vector and scaler:
                        X_scaled = scaler.transform([feature_vector])
                        rf_pred = rf_model.predict(X_scaled)[0]
                        predictions.append(rf_pred)
                except Exception as e:
                    logger.warning(f"RF prediction error for {property_name}: {str(e)}")
            
            # Combine predictions
            if predictions:
                if method == 'ensemble' and len(predictions) > 1:
                    extrapolated[property_name] = np.mean(predictions)
                elif method == 'gp' and property_name in self.gp_models:
                    extrapolated[property_name] = predictions[0]
                elif method == 'rf' and features and property_name in self.models:
                    extrapolated[property_name] = predictions[0]
                else:
                    extrapolated[property_name] = np.mean(predictions)
                
                # Add uncertainty estimate
                extrapolated[f'{property_name}_uncertainty'] = np.std(predictions) if len(predictions) > 1 else 0
            else:
                # Use fallback value
                extrapolated[property_name] = self._get_fallback_value(property_name)
                extrapolated[f'{property_name}_uncertainty'] = 0.5
        
        return extrapolated
    
    def _prepare_feature_vector(self, latitude: float, longitude: float, features: Dict) -> List:
        """Prepare feature vector for Random Forest prediction"""
        feature_vector = [
            latitude,
            longitude,
            features.get('elevation', 0),
            features.get('slope', 0),
            features.get('aspect', 0),
            features.get('ndvi', 0),
            features.get('ndwi', 0),
            features.get('evi', 0),
            features.get('lai', 0),
            features.get('soil_moisture', 0),
            features.get('rainfall', 0),
            features.get('temperature', 25),
            features.get('humidity', 60),
            self.land_cover_encoding.get(features.get('land_cover_class'), 0),
            self.soil_type_encoding.get(features.get('soil_type'), 0),
            features.get('proximity_to_water', 0),
            features.get('proximity_to_urban', 0)
        ]
        
        return feature_vector
    
    def extrapolate_to_grid(self, bounds: Dict, resolution: float = 0.01, 
                           features_grid: Dict = None) -> gpd.GeoDataFrame:
        """
        Extrapolate soil properties to a regular grid
        
        Args:
            bounds: Dictionary with 'min_lat', 'max_lat', 'min_lon', 'max_lon'
            resolution: Grid resolution in degrees
            features_grid: Dictionary of feature grids
        
        Returns:
            GeoDataFrame with extrapolated values
        """
        # Create grid
        lats = np.arange(bounds['min_lat'], bounds['max_lat'], resolution)
        lons = np.arange(bounds['min_lon'], bounds['max_lon'], resolution)
        
        results = []
        
        for lat in lats:
            for lon in lons:
                # Get features for this grid cell
                cell_features = {}
                if features_grid:
                    for feature_name, feature_grid in features_grid.items():
                        # Find nearest grid point (simplified)
                        cell_features[feature_name] = feature_grid.get(f"{lat:.2f}_{lon:.2f}", 0)
                
                # Extrapolate
                extrapolated = self.extrapolate_to_location(lat, lon, cell_features)
                
                # Create result record
                result = {
                    'latitude': lat,
                    'longitude': lon,
                    'geometry': Point(lon, lat)
                }
                result.update(extrapolated)
                results.append(result)
        
        # Create GeoDataFrame
        gdf = gpd.GeoDataFrame(results, crs='EPSG:4326')
        
        return gdf
    
    def calculate_fertility_index(self, soil_properties: Dict) -> float:
        """Calculate fertility index from soil properties"""
        # Weighted scoring system
        weights = {
            'nitrogen': 0.25,
            'phosphorus': 0.20,
            'potassium': 0.20,
            'organic_carbon': 0.25,
            'ph': 0.10
        }
        
        # Optimal ranges (normalized to 0-1)
        optimal_ranges = {
            'nitrogen': (150, 300),  # kg/ha
            'phosphorus': (20, 60),  # kg/ha
            'potassium': (100, 300),  # kg/ha
            'organic_carbon': (0.5, 2.0),  # %
            'ph': (6.5, 7.5)  # pH
        }
        
        score = 0
        total_weight = 0
        
        for property_name, weight in weights.items():
            if property_name in soil_properties:
                value = soil_properties[property_name]
                optimal_min, optimal_max = optimal_ranges[property_name]
                
                # Normalize to 0-1 scale
                if optimal_min <= value <= optimal_max:
                    normalized = 1.0
                elif value < optimal_min:
                    normalized = max(0, value / optimal_min)
                else:
                    normalized = max(0, 1 - (value - optimal_max) / optimal_max)
                
                score += normalized * weight
                total_weight += weight
        
        if total_weight > 0:
            fertility_index = (score / total_weight) * 100
        else:
            fertility_index = 0
        
        return fertility_index
    
    def classify_fertility_category(self, fertility_index: float) -> str:
        """Classify fertility index into categories"""
        if fertility_index >= 80:
            return 'high'
        elif fertility_index >= 50:
            return 'medium'
        else:
            return 'low'
    
    def validate_extrapolation(self, test_locations: pd.DataFrame) -> Dict:
        """Validate extrapolation accuracy using test locations"""
        results = {}
        
        for property_name in ['nitrogen', 'phosphorus', 'potassium', 'ph', 'organic_carbon']:
            if property_name not in self.models and property_name not in self.gp_models:
                continue
            
            true_values = []
            predicted_values = []
            
            for _, test_row in test_locations.iterrows():
                lat, lon = test_row['latitude'], test_row['longitude']
                
                # Extract features if available
                features = {}
                for col in self.feature_columns:
                    if col in test_row:
                        features[col] = test_row[col]
                
                # Get true value
                true_val = test_row.get(property_name) or test_row.get(f'{property_name}_n')
                if true_val is None or np.isnan(true_val):
                    continue
                
                # Predict
                predicted = self.extrapolate_to_location(lat, lon, features)
                pred_val = predicted.get(property_name)
                
                if pred_val is not None:
                    true_values.append(true_val)
                    predicted_values.append(pred_val)
            
            if true_values:
                mse = mean_squared_error(true_values, predicted_values)
                r2 = r2_score(true_values, predicted_values)
                rmse = np.sqrt(mse)
                mae = np.mean(np.abs(np.array(true_values) - np.array(predicted_values)))
                
                results[property_name] = {
                    'mse': mse,
                    'r2': r2,
                    'rmse': rmse,
                    'mae': mae,
                    'samples': len(true_values)
                }
        
        return results
    
    def save_model(self, path: str):
        """Save trained models"""
        model_data = {
            'models': self.models,
            'gp_models': self.gp_models,
            'scalers': self.scalers,
            'feature_columns': self.feature_columns,
            'land_cover_encoding': self.land_cover_encoding,
            'soil_type_encoding': self.soil_type_encoding,
            'metadata': {
                'training_date': datetime.now().isoformat(),
                'version': '1.0'
            }
        }
        joblib.dump(model_data, path)
        logger.info(f"Model saved to {path}")
    
    def load_model(self, path: str):
        """Load trained models"""
        try:
            data = joblib.load(path)
            self.models = data['models']
            self.gp_models = data['gp_models']
            self.scalers = data['scalers']
            self.feature_columns = data['feature_columns']
            self.land_cover_encoding = data['land_cover_encoding']
            self.soil_type_encoding = data['soil_type_encoding']
            logger.info(f"Model loaded from {path}")
        except Exception as e:
            logger.warning(f"Could not load model from {path}: {str(e)}")
            self.models = {key: None for key in self.models}
    
    def _fallback_extrapolation(self, latitude: float, longitude: float) -> Dict:
        """Fallback extrapolation based on regional averages"""
        # Regional soil averages for Andhra Pradesh
        regional_averages = {
            'nitrogen': 18.5,      # kg/ha
            'phosphorus': 16.2,    # kg/ha  
            'potassium': 14.8,     # kg/ha
            'ph': 6.8,             # pH scale
            'organic_carbon': 0.9   # percentage
        }
        
        # Add some spatial variation
        try:
            variation = 0.1 * np.sin(latitude * 0.1) * np.cos(longitude * 0.1)
        except:
            variation = 0
        
        extrapolated = {}
        for prop, base_value in regional_averages.items():
            extrapolated[prop] = max(0, base_value + variation * base_value)
            extrapolated[f'{prop}_uncertainty'] = 0.5
        
        extrapolated['location'] = {'latitude': latitude, 'longitude': longitude}
        extrapolated['model_version'] = 'fallback'
        extrapolated['confidence'] = 'low'
        extrapolated['warning'] = 'Using regional averages - model not trained'
        
        return extrapolated
    
    def _get_fallback_value(self, property_name: str) -> float:
        """Get fallback value for a property"""
        fallback_values = {
            'nitrogen': 18.5,
            'phosphorus': 16.2,
            'potassium': 14.8,
            'ph': 6.8,
            'organic_carbon': 0.9
        }
        return fallback_values.get(property_name, 0.0)
    
    def get_extrapolation_uncertainty(self, latitude: float, longitude: float) -> Dict:
        """Get uncertainty estimates for extrapolation"""
        uncertainty = {}
        
        for property_name in ['nitrogen', 'phosphorus', 'potassium', 'ph', 'organic_carbon']:
            if property_name in self.gp_models:
                gp_model = self.gp_models[property_name]
                coords = np.array([[latitude, longitude]])
                _, std = gp_model.predict(coords, return_std=True)
                uncertainty[property_name] = std[0]
        
        return uncertainty
