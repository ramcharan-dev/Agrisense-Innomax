"""
Crop Growth Stage Detection using CNN
"""
import tensorflow as tf
from tensorflow.keras.models import load_model, Model
from tensorflow.keras.preprocessing import image
from tensorflow.keras.applications import MobileNetV2, EfficientNetB0
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout, Input
from tensorflow.keras.optimizers import Adam
import numpy as np
from PIL import Image
import io
import base64
from typing import Dict, List, Optional
import logging
from datetime import datetime
import json

logger = logging.getLogger(__name__)


class CropStageDetector:
    def __init__(self, model_path: str = None):
        self.model = None
        self.stages = ['germination', 'vegetative', 'flowering', 'maturity']
        
        # Stage-specific characteristics and recommendations
        self.stage_info = {
            'germination': {
                'duration_days': (7, 15),  # Min, max days
                'description': 'Seed sprouting and initial leaf development',
                'visual_indicators': ['Small seedlings', '2-3 leaves', 'Light green color'],
                'nutrient_focus': 'phosphorus',  # Higher phosphorus for root development
                'water_requirement': 'low',
                'management_practices': ['Maintain soil moisture', 'Protect from birds', 'Monitor pest attack']
            },
            'vegetative': {
                'duration_days': (15, 45),
                'description': 'Active leaf and stem growth, tillering',
                'visual_indicators': ['Multiple leaves', 'Stem elongation', 'Tiller formation'],
                'nutrient_focus': 'nitrogen',  # High nitrogen for vegetative growth
                'water_requirement': 'medium',
                'management_practices': ['Apply nitrogen fertilizer', 'Weed control', 'Monitor irrigation']
            },
            'flowering': {
                'duration_days': (45, 65),
                'description': 'Panicle emergence and flowering',
                'visual_indicators': ['Panicle emergence', 'Flowering', 'Pollination'],
                'nutrient_focus': 'potassium',  # Higher potassium for flowering
                'water_requirement': 'high',
                'management_practices': ['Apply potassium fertilizer', 'Ensure adequate water', 'Monitor disease pressure']
            },
            'maturity': {
                'duration_days': (65, 120),
                'description': 'Grain filling and ripening',
                'visual_indicators': ['Grain filling', 'Leaf yellowing', 'Harvest readiness'],
                'nutrient_focus': 'none',  # Minimal fertilizer
                'water_requirement': 'low_to_medium',
                'management_practices': ['Reduce irrigation', 'Prepare for harvest', 'Monitor grain moisture']
            }
        }
        
        if model_path:
            try:
                self.load_model(model_path)
            except (OSError, IOError):
                logger.warning(f"Model file not found at {model_path}. Using fallback detection.")
                self.model = None  # Indicate model is not loaded
    
    def build_model(self, num_classes: int = None, base_model: str = 'mobilenet') -> tf.keras.Model:
        """Build CNN model for crop stage classification"""
        if num_classes is None:
            num_classes = len(self.stages)
        
        if base_model == 'mobilenet':
            base = MobileNetV2(include_top=False, weights='imagenet', input_shape=(224, 224, 3))
        elif base_model == 'efficientnet':
            base = EfficientNetB0(include_top=False, weights='imagenet', input_shape=(224, 224, 3))
        else:
            base = MobileNetV2(include_top=False, weights='imagenet', input_shape=(224, 224, 3))
        
        # Freeze base model
        base.trainable = False
        
        inputs = Input(shape=(224, 224, 3))
        x = base(inputs, training=False)
        x = GlobalAveragePooling2D()(x)
        x = Dense(256, activation='relu')(x)
        x = Dropout(0.4)(x)
        x = Dense(128, activation='relu')(x)
        x = Dropout(0.3)(x)
        outputs = Dense(num_classes, activation='softmax')(x)
        
        model = Model(inputs, outputs)
        
        model.compile(
            optimizer=Adam(learning_rate=0.001),
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        return model
    
    def preprocess_image(self, image_data: str) -> np.ndarray:
        """Preprocess image from base64"""
        try:
            # Decode base64
            image_bytes = base64.b64decode(image_data)
            img = Image.open(io.BytesIO(image_bytes))
            
            # Convert to RGB if necessary
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            # Resize to model input size
            img = img.resize((224, 224))
            
            # Convert to array
            img_array = image.img_to_array(img)
            img_array = np.expand_dims(img_array, axis=0)
            
            # Normalize
            if 'mobilenet' in str(type(self.model.layers[1])) if self.model else False:
                img_array = tf.keras.applications.mobilenet_v2.preprocess_input(img_array)
            elif 'efficientnet' in str(type(self.model.layers[1])) if self.model else False:
                img_array = tf.keras.applications.efficientnet.preprocess_input(img_array)
            else:
                img_array = img_array / 255.0  # Simple normalization
            
            return img_array
        
        except Exception as e:
            logger.error(f"Error preprocessing image: {str(e)}")
            raise ValueError(f"Invalid image data: {str(e)}")
    
    def predict(self, image_data: str, sowing_date: str = None) -> Dict:
        """
        Predict crop growth stage
        
        Args:
            image_data: Base64 encoded image
            sowing_date: Sowing date in YYYY-MM-DD format
        
        Returns:
            Dict with stage and confidence
        """
        if self.model is None:
            return self._fallback_prediction(sowing_date)
        
        img_array = self.preprocess_image(image_data)
        predictions = self.model.predict(img_array)[0]
        
        # Get predictions for all stages
        all_predictions = {}
        for i, stage in enumerate(self.stages):
            if i < len(predictions):
                all_predictions[stage] = float(predictions[i])
        
        # Get top prediction
        top_idx = np.argmax(predictions)
        confidence = float(predictions[top_idx])
        stage = self.stages[top_idx]
        
        # Calculate days after sowing if sowing date provided
        days_after_sowing = None
        expected_stage = None
        stage_deviation_days = None
        
        if sowing_date:
            try:
                from datetime import datetime
                sowing_dt = datetime.strptime(sowing_date, '%Y-%m-%d')
                current_dt = datetime.now()
                days_after_sowing = (current_dt - sowing_dt).days
                
                # Determine expected stage based on days after sowing
                expected_stage = self._get_expected_stage(days_after_sowing)
                
                # Calculate deviation
                if expected_stage:
                    expected_idx = self.stages.index(expected_stage)
                    actual_idx = self.stages.index(stage)
                    stage_deviation_days = self._calculate_stage_deviation(expected_idx, actual_idx, days_after_sowing)
                
            except Exception as e:
                logger.warning(f"Error calculating days after sowing: {str(e)}")
        
        # Get stage-specific recommendations
        stage_recommendations = self._get_stage_recommendations(stage)
        
        result = {
            'detected_stage': stage,
            'confidence': confidence,
            'all_predictions': all_predictions,
            'days_after_sowing': days_after_sowing,
            'expected_stage': expected_stage,
            'stage_deviation_days': stage_deviation_days,
            'stage_info': stage_recommendations,
            'growth_health': self._assess_growth_health(stage, days_after_sowing, expected_stage)
        }
        
        return result
    
    def _get_expected_stage(self, days_after_sowing: int) -> Optional[str]:
        """Determine expected crop stage based on days after sowing"""
        for stage, info in self.stage_info.items():
            min_days, max_days = info['duration_days']
            if min_days <= days_after_sowing <= max_days:
                return stage
        return None
    
    def _calculate_stage_deviation(self, expected_idx: int, actual_idx: int, days_after_sowing: int) -> int:
        """Calculate deviation in days between expected and actual stage"""
        if actual_idx == expected_idx:
            return 0
        
        # Simple approximation: each stage difference represents ~15 days
        stage_diff = actual_idx - expected_idx
        return stage_diff * 15
    
    def _get_stage_recommendations(self, stage: str) -> Dict:
        """Get stage-specific management recommendations"""
        if stage not in self.stage_info:
            return {}
        
        info = self.stage_info[stage]
        
        # Fertilizer recommendations based on stage
        fertilizer_recommendations = self._get_fertilizer_recommendations(stage)
        
        # Water management recommendations
        water_recommendations = self._get_water_recommendations(stage)
        
        # Pest and disease monitoring
        pest_disease_monitoring = self._get_pest_disease_monitoring(stage)
        
        return {
            'stage_name': stage,
            'description': info['description'],
            'duration_days': info['duration_days'],
            'visual_indicators': info['visual_indicators'],
            'nutrient_focus': info['nutrient_focus'],
            'water_requirement': info['water_requirement'],
            'management_practices': info['management_practices'],
            'fertilizer_recommendations': fertilizer_recommendations,
            'water_recommendations': water_recommendations,
            'pest_disease_monitoring': pest_disease_monitoring
        }
    
    def _get_fertilizer_recommendations(self, stage: str) -> Dict:
        """Get fertilizer recommendations for the stage"""
        recommendations = {
            'germination': {
                'nitrogen': 'Low (10-15 kg/ha)',
                'phosphorus': 'High (30-40 kg/ha)',
                'potassium': 'Medium (15-20 kg/ha)',
                'application': 'Basal dose at sowing',
                'notes': 'Focus on phosphorus for root development'
            },
            'vegetative': {
                'nitrogen': 'High (40-60 kg/ha)',
                'phosphorus': 'Medium (20-30 kg/ha)',
                'potassium': 'Medium (20-30 kg/ha)',
                'application': 'Split application',
                'notes': 'High nitrogen for vegetative growth'
            },
            'flowering': {
                'nitrogen': 'Low (10-15 kg/ha)',
                'phosphorus': 'Medium (20-25 kg/ha)',
                'potassium': 'High (30-40 kg/ha)',
                'application': 'Top dressing',
                'notes': 'High potassium for flowering and grain filling'
            },
            'maturity': {
                'nitrogen': 'Minimal',
                'phosphorus': 'Minimal',
                'potassium': 'Low (10-15 kg/ha)',
                'application': 'No application recommended',
                'notes': 'Avoid fertilizer to prevent delayed maturity'
            }
        }
        
        return recommendations.get(stage, {})
    
    def _get_water_recommendations(self, stage: str) -> Dict:
        """Get water management recommendations"""
        recommendations = {
            'germination': {
                'requirement': 'Low (2-3 cm/week)',
                'frequency': 'Every 2-3 days',
                'method': 'Light irrigation',
                'notes': 'Maintain soil moisture but avoid waterlogging'
            },
            'vegetative': {
                'requirement': 'Medium (4-5 cm/week)',
                'frequency': 'Every 4-5 days',
                'method': 'Flood or sprinkler',
                'notes': 'Ensure adequate water for active growth'
            },
            'flowering': {
                'requirement': 'High (5-7 cm/week)',
                'frequency': 'Every 3-4 days',
                'method': 'Flood irrigation',
                'notes': 'Critical period - ensure no water stress'
            },
            'maturity': {
                'requirement': 'Low to Medium (3-4 cm/week)',
                'frequency': 'Every 5-7 days',
                'method': 'Limited irrigation',
                'notes': 'Reduce water 2 weeks before harvest'
            }
        }
        
        return recommendations.get(stage, {})
    
    def _get_pest_disease_monitoring(self, stage: str) -> Dict:
        """Get pest and disease monitoring recommendations"""
        recommendations = {
            'germination': {
                'common_pests': ['Birds', 'Cutworms', 'Termites'],
                'common_diseases': ['Seed rot', 'Damping off'],
                'monitoring_frequency': 'Daily',
                'preventive_measures': ['Bird nets', 'Seed treatment']
            },
            'vegetative': {
                'common_pests': ['Leaf folder', 'Brown plant hopper', 'Hispa'],
                'common_diseases': ['Leaf blast', 'Bacterial leaf blight'],
                'monitoring_frequency': 'Every 3 days',
                'preventive_measures': ['Balanced fertilization', 'Field sanitation']
            },
            'flowering': {
                'common_pests': ['Stem borer', 'Gall midge', 'Ear head bug'],
                'common_diseases': ['Neck blast', 'Sheath blight'],
                'monitoring_frequency': 'Every 2 days',
                'preventive_measures': ['Proper irrigation', 'Disease scouting']
            },
            'maturity': {
                'common_pests': ['Rats', 'Birds'],
                'common_diseases': ['False smut', 'Ufra'],
                'monitoring_frequency': 'Weekly',
                'preventive_measures': ['Bird nets', 'Rat control']
            }
        }
        
        return recommendations.get(stage, {})
    
    def _assess_growth_health(self, detected_stage: str, days_after_sowing: int, expected_stage: str) -> Dict:
        """Assess overall growth health based on stage detection"""
        health_status = {
            'status': 'normal',
            'assessment': '',
            'recommendations': []
        }
        
        if days_after_sowing and expected_stage:
            if detected_stage == expected_stage:
                health_status['status'] = 'normal'
                health_status['assessment'] = 'Growth is on track'
            elif self.stages.index(detected_stage) < self.stages.index(expected_stage):
                health_status['status'] = 'delayed'
                health_status['assessment'] = 'Growth is delayed'
                health_status['recommendations'] = [
                    'Check nutrient deficiencies',
                    'Verify irrigation schedule',
                    'Monitor for pest/disease pressure'
                ]
            else:
                health_status['status'] = 'advanced'
                health_status['assessment'] = 'Growth is advanced'
                health_status['recommendations'] = [
                    'Check for excessive nitrogen',
                    'Verify sowing date accuracy',
                    'Monitor for premature maturity'
                ]
        else:
            health_status['assessment'] = 'Unable to assess - need sowing date'
        
        return health_status
    
    def batch_predict(self, image_data_list: List[str], sowing_dates: List[str] = None) -> List[Dict]:
        """Predict multiple images at once"""
        results = []
        
        for i, image_data in enumerate(image_data_list):
            try:
                sowing_date = sowing_dates[i] if sowing_dates and i < len(sowing_dates) else None
                result = self.predict(image_data, sowing_date)
                results.append(result)
            except Exception as e:
                logger.error(f"Error processing image {i}: {str(e)}")
                results.append({
                    'error': str(e),
                    'detected_stage': None,
                    'confidence': 0
                })
        
        return results
    
    def save_model(self, path: str):
        """Save model with metadata"""
        if self.model:
            # Save model
            self.model.save(path)
            
            # Save metadata
            metadata = {
                'stages': self.stages,
                'stage_info': self.stage_info,
                'training_date': datetime.now().isoformat(),
                'version': '1.0'
            }
            
            metadata_path = path.replace('.h5', '_metadata.json')
            with open(metadata_path, 'w') as f:
                json.dump(metadata, f, indent=2)
            
            logger.info(f"Model saved to {path}")
            logger.info(f"Metadata saved to {metadata_path}")
    
    def load_model(self, path: str):
        """Load trained model with metadata"""
        try:
            # Load model
            self.model = load_model(path)
            
            # Load metadata
            metadata_path = path.replace('.h5', '_metadata.json')
            try:
                with open(metadata_path, 'r') as f:
                    metadata = json.load(f)
                
                self.class_names = metadata.get('class_names', self.class_names)
                self.stage_mapping = metadata.get('stage_mapping', self.stage_mapping)
                
                logger.info(f"Loaded metadata from {metadata_path}")
            except FileNotFoundError:
                logger.warning(f"Metadata file not found: {metadata_path}")
            
            logger.info(f"Model loaded from {path}")
        
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            self.model = None  # Indicate model is not loaded
    
    def get_growth_timeline(self, sowing_date: str) -> Dict:
        """Get complete growth timeline from sowing date"""
        try:
            from datetime import datetime, timedelta
            sowing_dt = datetime.strptime(sowing_date, '%Y-%m-%d')
            
            timeline = {}
            current_day = 0
            
            for stage, info in self.stage_info.items():
                start_day = current_day
                end_day = current_day + info['duration_days'][1]  # Use max duration
                
                start_date = sowing_dt + timedelta(days=start_day)
                end_date = sowing_dt + timedelta(days=end_day)
                
                timeline[stage] = {
                    'start_day': start_day,
                    'end_day': end_day,
                    'start_date': start_date.strftime('%Y-%m-%d'),
                    'end_date': end_date.strftime('%Y-%m-%d'),
                    'description': info['description'],
                    'key_activities': info['management_practices']
                }
                
                current_day = start_day
            
            return timeline
        
        except Exception as e:
            logger.error(f"Error creating timeline: {str(e)}")
            return {}
    
    def _fallback_prediction(self, sowing_date: str = None) -> Dict:
        """Fallback prediction when model is not available"""
        # Use sowing date to estimate stage, default to vegetative
        if sowing_date:
            try:
                from datetime import datetime
                sowing = datetime.strptime(sowing_date, '%Y-%m-%d')
                days_since_sowing = (datetime.now() - sowing).days
                
                if days_since_sowing <= 15:
                    stage = 'germination'
                elif days_since_sowing <= 45:
                    stage = 'vegetative'
                elif days_since_sowing <= 65:
                    stage = 'flowering'
                else:
                    stage = 'maturity'
            except:
                stage = 'vegetative'
        else:
            stage = 'vegetative'
        
        return {
            'stage': stage,
            'confidence': 0.6,
            'all_predictions': {s: (0.8 if s == stage else 0.1) for s in self.stages},
            'stage_info': self.stage_info[stage],
            'days_since_sowing': days_since_sowing if sowing_date else None,
            'model_version': 'fallback',
            'warning': 'ML model not available - using date-based estimation'
        }
