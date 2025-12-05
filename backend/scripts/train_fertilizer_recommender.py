"""
Training script for Fertilizer Recommendation Model
Ensemble: Random Forest + XGBoost + LightGBM
"""
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
import joblib
import logging
from datetime import datetime
import os
import sys

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.ml_models.fertilizer_recommender import FertilizerRecommender
from app.config import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def load_training_data():
    """Load training data from various sources"""
    try:
        # Load soil health card data
        soil_data_path = os.path.join(settings.DATA_PATH, 'soil_health_cards.csv')
        if os.path.exists(soil_data_path):
            soil_data = pd.read_csv(soil_data_path)
            logger.info(f"Loaded {len(soil_data)} soil health records")
        else:
            # Generate synthetic data for demonstration
            soil_data = generate_synthetic_soil_data(1000)
            logger.info("Generated synthetic soil data")
        
        # Load fertilizer recommendation data
        fertilizer_data_path = os.path.join(settings.DATA_PATH, 'fertilizer_recommendations.csv')
        if os.path.exists(fertilizer_data_path):
            fertilizer_data = pd.read_csv(fertilizer_data_path)
            logger.info(f"Loaded {len(fertilizer_data)} fertilizer recommendations")
        else:
            # Generate synthetic fertilizer recommendations
            fertilizer_data = generate_synthetic_fertilizer_data(soil_data)
            logger.info("Generated synthetic fertilizer recommendations")
        
        # Load weather data
        weather_data_path = os.path.join(settings.DATA_PATH, 'weather_data.csv')
        if os.path.exists(weather_data_path):
            weather_data = pd.read_csv(weather_data_path)
            logger.info(f"Loaded {len(weather_data)} weather records")
        else:
            # Generate synthetic weather data
            weather_data = generate_synthetic_weather_data(soil_data)
            logger.info("Generated synthetic weather data")
        
        # Load satellite data
        satellite_data_path = os.path.join(settings.DATA_PATH, 'satellite_data.csv')
        if os.path.exists(satellite_data_path):
            satellite_data = pd.read_csv(satellite_data_path)
            logger.info(f"Loaded {len(satellite_data)} satellite records")
        else:
            # Generate synthetic satellite data
            satellite_data = generate_synthetic_satellite_data(soil_data)
            logger.info("Generated synthetic satellite data")
        
        # Merge all datasets
        merged_data = merge_datasets(soil_data, fertilizer_data, weather_data, satellite_data)
        
        return merged_data
    
    except Exception as e:
        logger.error(f"Error loading training data: {str(e)}")
        raise


def generate_synthetic_soil_data(n_samples=1000):
    """Generate synthetic soil health card data"""
    np.random.seed(42)
    
    data = {
        'land_parcel_id': [f'LP_{i:06d}' for i in range(n_samples)],
        'farmer_id': [f'F_{i%500:06d}' for i in range(n_samples)],
        'district': np.random.choice(['NTR', 'Krishna', 'Guntur', 'Prakasam', 'Nellore'], n_samples),
        'mandal': [f'Mandal_{i%20}' for i in range(n_samples)],
        'village': [f'Village_{i%50}' for i in range(n_samples)],
        'test_date': pd.date_range('2023-01-01', periods=n_samples, freq='D'),
        'nitrogen_n': np.random.normal(120, 40, n_samples),
        'phosphorus_p': np.random.normal(25, 10, n_samples),
        'potassium_k': np.random.normal(180, 60, n_samples),
        'sulphur_s': np.random.normal(15, 5, n_samples),
        'calcium_ca': np.random.normal(2000, 500, n_samples),
        'magnesium_mg': np.random.normal(300, 100, n_samples),
        'zinc_zn': np.random.normal(1.2, 0.5, n_samples),
        'boron_b': np.random.normal(0.8, 0.3, n_samples),
        'iron_fe': np.random.normal(8, 3, n_samples),
        'manganese_mn': np.random.normal(12, 4, n_samples),
        'copper_cu': np.random.normal(2, 0.8, n_samples),
        'ph': np.random.normal(7.2, 0.8, n_samples),
        'ec': np.random.normal(0.8, 0.3, n_samples),
        'organic_carbon': np.random.normal(0.8, 0.4, n_samples),
        'soil_texture': np.random.choice(['Clay', 'Loam', 'Sandy', 'Silt'], n_samples),
        'soil_type': np.random.choice(['Red', 'Black', 'Alluvial', 'Laterite'], n_samples),
        'agro_climatic_zone': np.random.choice(['Zone_1', 'Zone_2', 'Zone_3'], n_samples)
    }
    
    # Add location coordinates
    data['latitude'] = np.random.uniform(15.5, 17.0, n_samples)
    data['longitude'] = np.random.uniform(80.0, 81.5, n_samples)
    
    # Ensure non-negative values
    for col in ['nitrogen_n', 'phosphorus_p', 'potassium_k', 'sulphur_s', 'calcium_ca', 
                'magnesium_mg', 'zinc_zn', 'boron_b', 'iron_fe', 'manganese_mn', 'copper_cu']:
        data[col] = np.abs(data[col])
    
    return pd.DataFrame(data)


def generate_synthetic_fertilizer_data(soil_data):
    """Generate synthetic fertilizer recommendations based on soil data"""
    n_samples = len(soil_data)
    
    # Generate crop information
    crops = ['Rice', 'Wheat', 'Cotton', 'Chilli', 'Turmeric', 'Maize', 'Sugarcane']
    seasons = ['Rabi', 'Kharif']
    stages = ['germination', 'vegetative', 'flowering', 'maturity']
    
    data = {
        'land_parcel_id': soil_data['land_parcel_id'],
        'crop_name': np.random.choice(crops, n_samples),
        'crop_variety': [f'Variety_{i%5}' for i in range(n_samples)],
        'sowing_date': pd.date_range('2023-06-01', periods=n_samples, freq='2D'),
        'area_acres': np.random.uniform(1, 10, n_samples),
        'season': np.random.choice(seasons, n_samples),
        'crop_stage': np.random.choice(stages, n_samples)
    }
    
    # Calculate fertilizer recommendations based on soil data and crop requirements
    df = pd.DataFrame(data)
    
    # Base recommendations (kg/acre)
    df['nitrogen_recommendation'] = (
        np.maximum(20 - soil_data['nitrogen_n'] * 0.1, 5) * 
        np.where(df['crop_name'] == 'Rice', 1.2, 1.0) *
        np.where(df['crop_stage'] == 'vegetative', 1.3, 1.0)
    )
    
    df['phosphorus_recommendation'] = (
        np.maximum(15 - soil_data['phosphorus_p'] * 0.3, 3) *
        np.where(df['crop_stage'] == 'germination', 1.5, 1.0)
    )
    
    df['potassium_recommendation'] = (
        np.maximum(25 - soil_data['potassium_k'] * 0.05, 5) *
        np.where(df['crop_stage'] == 'flowering', 1.4, 1.0)
    )
    
    # Add some randomness
    df['nitrogen_recommendation'] += np.random.normal(0, 5, n_samples)
    df['phosphorus_recommendation'] += np.random.normal(0, 3, n_samples)
    df['potassium_recommendation'] += np.random.normal(0, 4, n_samples)
    
    # Ensure positive values
    df['nitrogen_recommendation'] = np.maximum(df['nitrogen_recommendation'], 5)
    df['phosphorus_recommendation'] = np.maximum(df['phosphorus_recommendation'], 3)
    df['potassium_recommendation'] = np.maximum(df['potassium_recommendation'], 5)
    
    return df


def generate_synthetic_weather_data(soil_data):
    """Generate synthetic weather data"""
    n_samples = len(soil_data)
    
    # Seasonal weather patterns
    data = {
        'land_parcel_id': soil_data['land_parcel_id'],
        'temperature': np.random.normal(30, 5, n_samples),
        'humidity': np.random.normal(70, 15, n_samples),
        'rainfall': np.random.exponential(10, n_samples),  # Exponential distribution for rainfall
        'wind_speed': np.random.normal(8, 3, n_samples),
        'pressure': np.random.normal(1010, 5, n_samples)
    }
    
    # Ensure realistic ranges
    data['temperature'] = np.clip(data['temperature'], 15, 45)
    data['humidity'] = np.clip(data['humidity'], 20, 95)
    data['rainfall'] = np.clip(data['rainfall'], 0, 100)
    data['wind_speed'] = np.clip(data['wind_speed'], 0, 25)
    
    return pd.DataFrame(data)


def generate_synthetic_satellite_data(soil_data):
    """Generate synthetic satellite data"""
    n_samples = len(soil_data)
    
    # Generate vegetation indices based on soil fertility
    fertility_score = (
        soil_data['nitrogen_n'] / 200 + 
        soil_data['phosphorus_p'] / 50 + 
        soil_data['potassium_k'] / 300 + 
        soil_data['organic_carbon'] * 0.5
    ) / 4
    
    data = {
        'land_parcel_id': soil_data['land_parcel_id'],
        'ndvi': np.clip(fertility_score * 0.8 + np.random.normal(0, 0.1, n_samples), 0, 1),
        'evi': np.clip(fertility_score * 0.7 + np.random.normal(0, 0.08, n_samples), 0, 1),
        'ndwi': np.random.normal(0.3, 0.2, n_samples),
        'lai': np.clip(fertility_score * 3 + np.random.normal(0, 0.5, n_samples), 0, 6),
        'soil_moisture': np.clip(fertility_score + np.random.normal(0, 0.15, n_samples), 0, 1)
    }
    
    return pd.DataFrame(data)


def merge_datasets(soil_data, fertilizer_data, weather_data, satellite_data):
    """Merge all datasets into one training dataset"""
    # Start with soil data
    merged = soil_data.copy()
    
    # Merge fertilizer data
    merged = pd.merge(merged, fertilizer_data, on='land_parcel_id', how='inner')
    
    # Merge weather data
    merged = pd.merge(merged, weather_data, on='land_parcel_id', how='inner')
    
    # Merge satellite data
    merged = pd.merge(merged, satellite_data, on='land_parcel_id', how='inner')
    
    # Add derived features
    merged = add_derived_features(merged)
    
    logger.info(f"Final merged dataset: {len(merged)} samples, {len(merged.columns)} features")
    
    return merged


def add_derived_features(df):
    """Add derived features for better model performance"""
    # Soil fertility index
    df['soil_fertility_index'] = (
        (df['nitrogen_n'] / 200) * 0.3 +
        (df['phosphorus_p'] / 50) * 0.25 +
        (df['potassium_k'] / 300) * 0.25 +
        (df['organic_carbon'] * 0.5) * 0.2
    ) * 100
    
    # Nutrient ratios
    df['np_ratio'] = df['nitrogen_n'] / (df['phosphorus_p'] + 1)
    df['nk_ratio'] = df['nitrogen_n'] / (df['potassium_k'] + 1)
    df['pk_ratio'] = df['phosphorus_p'] / (df['potassium_k'] + 1)
    
    # Micronutrient index
    df['micronutrient_index'] = (
        (df['zinc_zn'] / 2) * 0.3 +
        (df['boron_b'] / 1.5) * 0.3 +
        (df['iron_fe'] / 10) * 0.2 +
        (df['manganese_mn'] / 15) * 0.2
    )
    
    # Weather stress index
    df['heat_stress_index'] = np.where(df['temperature'] > 35, (df['temperature'] - 35) * 2, 0)
    df['drought_stress_index'] = np.where(df['rainfall'] < 5, (5 - df['rainfall']) * 0.5, 0)
    
    # Satellite-based health score
    df['vegetation_health_score'] = (
        df['ndvi'] * 0.4 +
        df['evi'] * 0.3 +
        df['lai'] / 6 * 0.3
    )
    
    return df


def prepare_features_and_targets(df):
    """Prepare features and target variables for training"""
    # Feature columns
    feature_columns = [
        'nitrogen_n', 'phosphorus_p', 'potassium_k', 'sulphur_s', 'calcium_ca', 'magnesium_mg',
        'zinc_zn', 'boron_b', 'iron_fe', 'manganese_mn', 'copper_cu',
        'ph', 'ec', 'organic_carbon',
        'temperature', 'humidity', 'rainfall', 'wind_speed',
        'ndvi', 'evi', 'lai', 'soil_moisture',
        'soil_fertility_index', 'np_ratio', 'nk_ratio', 'pk_ratio',
        'micronutrient_index', 'heat_stress_index', 'drought_stress_index',
        'vegetation_health_score', 'area_acres'
    ]
    
    # Add encoded categorical features
    categorical_columns = ['crop_name', 'season', 'crop_stage', 'soil_texture', 'soil_type', 'agro_climatic_zone']
    
    # Encode categorical variables
    label_encoders = {}
    for col in categorical_columns:
        if col in df.columns:
            le = LabelEncoder()
            df[col + '_encoded'] = le.fit_transform(df[col].astype(str))
            label_encoders[col] = le
            feature_columns.append(col + '_encoded')
    
    # Prepare features
    X = df[feature_columns].copy()
    
    # Handle missing values
    X = X.fillna(X.mean())
    
    # Prepare targets
    y = {
        'nitrogen': df['nitrogen_recommendation'],
        'phosphorus': df['phosphorus_recommendation'],
        'potassium': df['potassium_recommendation']
    }
    
    return X, y, feature_columns, label_encoders


def train_and_evaluate_model(X, y, feature_columns):
    """Train and evaluate the fertilizer recommendation model"""
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    # Initialize model
    model = FertilizerRecommender()
    
    # Train model
    logger.info("Training fertilizer recommendation model...")
    model.train(X_train, y_train)
    
    # Evaluate model
    logger.info("Evaluating model performance...")
    test_results = {}
    
    for nutrient in ['nitrogen', 'phosphorus', 'potassium']:
        y_true = y_test[nutrient]
        y_pred = []
        
        # Get predictions for test set
        for idx, row in X_test.iterrows():
            features = {
                'soil_nitrogen': row.get('nitrogen_n', 0),
                'soil_phosphorus': row.get('phosphorus_p', 0),
                'soil_potassium': row.get('potassium_k', 0),
                'ph': row.get('ph', 7.0),
                'ec': row.get('ec', 0.5),
                'organic_carbon': row.get('organic_carbon', 0.5),
                'iron': row.get('iron_fe', 5.0),
                'manganese': row.get('manganese_mn', 5.0),
                'zinc': row.get('zinc_zn', 1.0),
                'boron': row.get('boron_b', 0.5),
                'temperature': row.get('temperature', 25.0),
                'rainfall': row.get('rainfall', 50.0),
                'humidity': row.get('humidity', 60.0),
                'ndvi': row.get('ndvi', 0.5),
                'fertility_index': row.get('soil_fertility_index', 50.0),
                'crop_name': 'Rice',  # Default
                'agro_climatic_zone': 'Zone_1',  # Default
                'season': 'Kharif',  # Default
                'crop_stage': 'vegetative',  # Default
                'area_acres': row.get('area_acres', 1.0)
            }
            
            prediction = model.predict(features)
            y_pred.append(prediction[nutrient])
        
        y_pred = np.array(y_pred)
        
        # Calculate metrics
        mse = mean_squared_error(y_true, y_pred)
        rmse = np.sqrt(mse)
        mae = mean_absolute_error(y_true, y_pred)
        r2 = r2_score(y_true, y_pred)
        
        test_results[nutrient] = {
            'mse': mse,
            'rmse': rmse,
            'mae': mae,
            'r2': r2
        }
        
        logger.info(f"{nutrient.capitalize()} - MSE: {mse:.4f}, RMSE: {rmse:.4f}, MAE: {mae:.4f}, R2: {r2:.4f}")
    
    return model, test_results


def save_model_and_metadata(model, test_results, feature_columns, label_encoders):
    """Save trained model and metadata"""
    # Create models directory if it doesn't exist
    models_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'models_data')
    os.makedirs(models_dir, exist_ok=True)
    
    # Save model
    model_path = os.path.join(models_dir, 'fertilizer_model.pkl')
    model.save_model(model_path)
    
    # Save metadata
    metadata = {
        'model_version': '2.0.0',
        'training_date': datetime.now().isoformat(),
        'feature_columns': feature_columns,
        'label_encoders': {k: v.classes_.tolist() for k, v in label_encoders.items()},
        'test_results': test_results,
        'performance_summary': {
            'average_r2': np.mean([r['r2'] for r in test_results.values()]),
            'average_rmse': np.mean([r['rmse'] for r in test_results.values()])
        }
    }
    
    metadata_path = os.path.join(models_dir, 'fertilizer_model_metadata.json')
    import json
    with open(metadata_path, 'w') as f:
        json.dump(metadata, f, indent=2)
    
    logger.info(f"Model saved to {model_path}")
    logger.info(f"Metadata saved to {metadata_path}")
    
    return model_path, metadata_path


def main():
    """Main training function"""
    logger.info("Starting fertilizer recommendation model training...")
    
    try:
        # Load training data
        logger.info("Loading training data...")
        training_data = load_training_data()
        
        # Prepare features and targets
        logger.info("Preparing features and targets...")
        X, y, feature_columns, label_encoders = prepare_features_and_targets(training_data)
        
        # Train and evaluate model
        logger.info("Training and evaluating model...")
        model, test_results = train_and_evaluate_model(X, y, feature_columns)
        
        # Save model and metadata
        logger.info("Saving model and metadata...")
        model_path, metadata_path = save_model_and_metadata(
            model, test_results, feature_columns, label_encoders
        )
        
        # Print summary
        logger.info("\n" + "="*50)
        logger.info("TRAINING COMPLETED SUCCESSFULLY")
        logger.info("="*50)
        logger.info(f"Model saved to: {model_path}")
        logger.info(f"Metadata saved to: {metadata_path}")
        logger.info("\nPerformance Summary:")
        for nutrient, metrics in test_results.items():
            logger.info(f"  {nutrient.capitalize()}:")
            logger.info(f"    R2 Score: {metrics['r2']:.4f}")
            logger.info(f"    RMSE: {metrics['rmse']:.4f}")
            logger.info(f"    MAE: {metrics['mae']:.4f}")
        
        logger.info("\nAverage Performance:")
        avg_r2 = np.mean([r['r2'] for r in test_results.values()])
        avg_rmse = np.mean([r['rmse'] for r in test_results.values()])
        logger.info(f"  Average R2: {avg_r2:.4f}")
        logger.info(f"  Average RMSE: {avg_rmse:.4f}")
        
        if avg_r2 >= 0.7:
            logger.info("✅ Model meets target accuracy (R2 ≥ 0.7)")
        else:
            logger.warning("⚠️ Model below target accuracy (R2 < 0.7)")
        
    except Exception as e:
        logger.error(f"Training failed: {str(e)}")
        raise


if __name__ == "__main__":
    main()
