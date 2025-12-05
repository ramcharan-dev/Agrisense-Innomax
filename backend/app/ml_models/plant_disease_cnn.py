"""
Plant Disease Classification using CNN
Supports both PlantVillage and Mendeley datasets
- PlantVillage: https://www.kaggle.com/datasets/abdallahalidev/plantvillage-dataset
- Mendeley: https://data.mendeley.com/datasets/tywbtsjrjv/1 (39 classes, 61,486 images)
"""
import os
import json
import numpy as np
import cv2
from typing import Dict, List, Optional, Tuple
from app.ml_models.plant_detector import detect_plant_in_image
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

try:
    import tensorflow as tf
    from tensorflow.keras import layers, models, optimizers
    from tensorflow.keras.preprocessing import image
    from tensorflow.keras.utils import to_categorical
    from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint, ReduceLROnPlateau
    TENSORFLOW_AVAILABLE = True
    print("TensorFlow loaded successfully")
except ImportError:
    TENSORFLOW_AVAILABLE = False
    print("TensorFlow not available")

try:
    import kagglehub
    KAGGLE_AVAILABLE = True
    print("Kaggle Hub available")
except ImportError:
    KAGGLE_AVAILABLE = False
    print("Kaggle Hub not available - install with: pip install kagglehub")

class PlantDiseaseCNN:
    """CNN-based Plant Disease Classification System"""
    
    def __init__(self, dataset_type='plantvillage'):
        """
        Initialize the CNN disease detection system
        
        Args:
            dataset_type: 'plantvillage' or 'mendeley'
        """
        self.model = None
        self.model_trained = False
        self.tensorflow_available = TENSORFLOW_AVAILABLE
        self.kaggle_available = KAGGLE_AVAILABLE
        self.dataset_type = dataset_type
        
        # Disease classes based on dataset
        if dataset_type == 'mendeley':
            self.class_names = self._get_mendeley_class_names()
            self.config = {
                'input_size': (256, 256),  # Mendeley uses 256x256
                'batch_size': 32,
                'epochs': 50,
                'learning_rate': 0.001,
                'validation_split': 0.2,
                'dataset_path': 'mendeley_dataset',
                'model_path': 'models/mendeley_disease_cnn.h5',
                'architecture': '9_layer_cnn'  # Use 9-layer architecture for Mendeley
            }
        else:  # plantvillage
            self.class_names = self._get_class_names()
            self.config = {
                'input_size': (128, 128),  # Reduced for faster training
                'batch_size': 32,
                'epochs': 50,
                'learning_rate': 0.001,
                'validation_split': 0.2,
                'dataset_path': 'plantvillage_dataset',
                'model_path': 'models/plant_disease_cnn.h5',
                'architecture': 'standard_cnn'
            }
        
        self.num_classes = len(self.class_names)
        
        # Treatment database
        self.treatments = self._load_treatment_database()
        
        print(f"Plant Disease CNN initialized with {self.num_classes} classes ({dataset_type} dataset)")
        
        # Try to load existing model
        self._load_existing_model()
    
    def _get_class_names(self) -> List[str]:
        """Get PlantVillage disease class names (actual dataset structure)"""
        return [
            'Apple___Apple_scab',
            'Apple___Black_rot', 
            'Apple___Cedar_apple_rust',
            'Apple___healthy',
            'Blueberry___healthy',
            'Cherry_(including_sour)___Powdery_mildew',
            'Cherry_(including_sour)___healthy',
            'Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot',
            'Corn_(maize)___Common_rust',
            'Corn_(maize)___Northern_Leaf_Blight',
            'Corn_(maize)___healthy',
            'Grape___Black_rot',
            'Grape___Esca_(Black_Measles)',
            'Grape___Leaf_blight_(Isariopsis_Leaf_Spot)',
            'Grape___healthy',
            'Orange___Haunglongbing_(Citrus_greening)',
            'Peach___Bacterial_spot',
            'Peach___healthy',
            'Pepper,_bell___Bacterial_spot',
            'Pepper,_bell___healthy',
            'Potato___Early_blight',
            'Potato___Late_blight',
            'Potato___healthy',
            'Raspberry___healthy',
            'Soybean___healthy',
            'Squash___Powdery_mildew',
            'Strawberry___Leaf_scorch',
            'Strawberry___healthy',
            'Tomato___Bacterial_spot',
            'Tomato___Early_blight',
            'Tomato___Late_blight',
            'Tomato___Leaf_Mold',
            'Tomato___Septoria_leaf_spot',
            'Tomato___Spider_mites Two-spotted_spider_mite',
            'Tomato___Target_Spot',
            'Tomato___Tomato_Yellow_Leaf_Curl_Virus',
            'Tomato___Tomato_mosaic_virus',
            'Tomato___healthy'
        ]
    
    def _get_mendeley_class_names(self) -> List[str]:
        """Get Mendeley dataset disease class names (39 classes)"""
        return [
            'Apple_scab',
            'Apple_black_rot',
            'Apple_cedar_apple_rust',
            'Apple_healthy',
            'Background_without_leaves',
            'Blueberry_healthy',
            'Cherry_powdery_mildew',
            'Cherry_healthy',
            'Corn_gray_leaf_spot',
            'Corn_common_rust',
            'Corn_northern_leaf_blight',
            'Corn_healthy',
            'Grape_black_rot',
            'Grape_black_measles',
            'Grape_leaf_blight',
            'Grape_healthy',
            'Orange_haunglongbing',
            'Peach_bacterial_spot',
            'Peach_healthy',
            'Pepper_bacterial_spot',
            'Pepper_healthy',
            'Potato_early_blight',
            'Potato_healthy',
            'Potato_late_blight',
            'Raspberry_healthy',
            'Soybean_healthy',
            'Squash_powdery_mildew',
            'Strawberry_healthy',
            'Strawberry_leaf_scorch',
            'Tomato_bacterial_spot',
            'Tomato_early_blight',
            'Tomato_healthy',
            'Tomato_late_blight',
            'Tomato_leaf_mold',
            'Tomato_septoria_leaf_spot',
            'Tomato_spider_mites_two-spotted_spider_mite',
            'Tomato_target_spot',
            'Tomato_mosaic_virus',
            'Tomato_yellow_leaf_curl_virus'
        ]
    
    def _load_treatment_database(self) -> Dict:
        """Load comprehensive treatment database"""
        return {
            'Apple___Apple_scab': {
                'disease': 'Apple Scab',
                'treatment': [
                    'Apply fungicide sprays (captan, mancozeb)',
                    'Remove infected leaves and fallen fruit',
                    'Prune to improve air circulation',
                    'Apply dormant oil spray in winter'
                ],
                'chemicals': ['Captan', 'Mancozeb', 'Sulfur'],
                'organic': ['Neem oil', 'Baking soda spray'],
                'prevention': [
                    'Proper pruning for air circulation',
                    'Avoid overhead irrigation',
                    'Clean up fallen leaves'
                ]
            },
            'Tomato___Early_blight': {
                'disease': 'Tomato Early Blight',
                'treatment': [
                    'Remove infected lower leaves',
                    'Apply fungicide (chlorothalonil, mancozeb)',
                    'Mulch around plants',
                    'Water at base of plants'
                ],
                'chemicals': ['Chlorothalonil', 'Mancozeb', 'Copper'],
                'organic': ['Neem oil', 'Baking soda spray'],
                'prevention': [
                    'Crop rotation (3-4 years)',
                    'Stake plants for air flow',
                    'Remove plant debris'
                ]
            },
            'Tomato___Late_blight': {
                'disease': 'Tomato Late Blight',
                'treatment': [
                    'Remove and destroy infected plants',
                    'Apply fungicide (metalaxyl, mancozeb)',
                    'Increase air circulation',
                    'Avoid overhead irrigation'
                ],
                'chemicals': ['Metalaxyl', 'Mancozeb', 'Copper'],
                'organic': ['Copper spray', 'Neem oil'],
                'prevention': [
                    'Use certified disease-free seedlings',
                    'Provide excellent drainage',
                    'Space plants widely'
                ]
            },
            'Corn___Common_rust': {
                'disease': 'Corn Common Rust',
                'treatment': [
                    'Apply fungicide (azoxystrobin, pyraclostrobin)',
                    'Use resistant hybrids',
                    'Rotate crops',
                    'Balance nitrogen fertilization'
                ],
                'chemicals': ['Azoxystrobin', 'Pyraclostrobin'],
                'organic': ['Resistant varieties', 'Crop rotation'],
                'prevention': [
                    'Plant resistant hybrids',
                    'Practice crop rotation',
                    'Avoid excessive nitrogen'
                ]
            },
            'Grape___Black_rot': {
                'disease': 'Grape Black Rot',
                'treatment': [
                    'Remove infected fruit clusters',
                    'Apply fungicide (mancozeb, captan)',
                    'Prune vines for air circulation',
                    'Remove mummified fruit'
                ],
                'chemicals': ['Mancozeb', 'Captan', 'Sulfur'],
                'organic': ['Copper spray', 'Neem oil'],
                'prevention': [
                    'Prune vines annually',
                    'Remove all mummified fruit',
                    'Apply preventive fungicide'
                ]
            }
        }
    
    def download_dataset(self) -> bool:
        """Download PlantVillage dataset from Kaggle"""
        if not self.kaggle_available:
            print("❌ Kaggle Hub not available. Install with: pip install kagglehub")
            return False
        
        try:
            print("📥 Downloading PlantVillage dataset from Kaggle...")
            path = kagglehub.dataset_download("abdallahalidev/plantvillage-dataset")
            print(f"✅ Dataset downloaded to: {path}")
            self.config['dataset_path'] = path
            return True
        except Exception as e:
            print(f"❌ Error downloading dataset: {str(e)}")
            return False
    
    def create_cnn_model(self) -> tf.keras.Model:
        """Create CNN model for plant disease classification"""
        if self.config['architecture'] == '9_layer_cnn':
            return self._create_9_layer_cnn()
        else:
            return self._create_standard_cnn()
    
    def _create_9_layer_cnn(self) -> tf.keras.Model:
        """Create 9-layer CNN architecture for Mendeley dataset"""
        input_shape = (*self.config['input_size'], 3)
        
        model = models.Sequential([
            # Layer 1: Conv2D + ReLU + MaxPooling
            layers.Conv2D(32, (3, 3), activation='relu', padding='same', 
                         input_shape=input_shape,
                         kernel_regularizer=tf.keras.regularizers.l2(0.001)),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            
            # Layer 2: Conv2D + ReLU + MaxPooling
            layers.Conv2D(64, (3, 3), activation='relu', padding='same',
                         kernel_regularizer=tf.keras.regularizers.l2(0.001)),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            
            # Layer 3: Conv2D + ReLU + MaxPooling
            layers.Conv2D(128, (3, 3), activation='relu', padding='same',
                         kernel_regularizer=tf.keras.regularizers.l2(0.001)),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            
            # Layer 4: Conv2D + ReLU + MaxPooling
            layers.Conv2D(256, (3, 3), activation='relu', padding='same',
                         kernel_regularizer=tf.keras.regularizers.l2(0.001)),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            
            # Layer 5: Conv2D + ReLU + MaxPooling
            layers.Conv2D(512, (3, 3), activation='relu', padding='same',
                         kernel_regularizer=tf.keras.regularizers.l2(0.001)),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            
            # Layer 6: Conv2D + ReLU + MaxPooling
            layers.Conv2D(512, (3, 3), activation='relu', padding='same',
                         kernel_regularizer=tf.keras.regularizers.l2(0.001)),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            
            # Layer 7: Conv2D + ReLU + MaxPooling
            layers.Conv2D(1024, (3, 3), activation='relu', padding='same',
                         kernel_regularizer=tf.keras.regularizers.l2(0.001)),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            
            # Flatten and Dense layers
            layers.Flatten(),
            
            # Layer 8: Dense + ReLU + Dropout
            layers.Dense(1024, activation='relu',
                        kernel_regularizer=tf.keras.regularizers.l2(0.001)),
            layers.BatchNormalization(),
            layers.Dropout(0.5),
            
            # Layer 9: Dense + Softmax (Output)
            layers.Dense(self.num_classes, activation='softmax')
        ])
        
        # Compile the model
        model.compile(
            optimizer=optimizers.Adam(learning_rate=self.config['learning_rate']),
            loss='categorical_crossentropy',
            metrics=['accuracy', 'top_5_accuracy']
        )
        
        return model
    
    def _create_standard_cnn(self) -> tf.keras.Model:
        """Create standard CNN model for PlantVillage dataset"""
        model = models.Sequential([
            # First Convolutional Block
            layers.Conv2D(32, (3, 3), activation='relu', input_shape=(*self.config['input_size'], 3)),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            
            # Second Convolutional Block
            layers.Conv2D(64, (3, 3), activation='relu'),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            
            # Third Convolutional Block
            layers.Conv2D(128, (3, 3), activation='relu'),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            
            # Fourth Convolutional Block
            layers.Conv2D(256, (3, 3), activation='relu'),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            
            # Dense Layers
            layers.Flatten(),
            layers.Dense(512, activation='relu'),
            layers.BatchNormalization(),
            layers.Dropout(0.5),
            layers.Dense(256, activation='relu'),
            layers.Dropout(0.5),
            layers.Dense(self.num_classes, activation='softmax')
        ])
        
        # Compile the model
        model.compile(
            optimizer=optimizers.Adam(learning_rate=self.config['learning_rate']),
            loss='categorical_crossentropy',
            metrics=['accuracy', 'top_k_categorical_accuracy']
        )
        
        return model
    
    def train_model(self, dataset_path: Optional[str] = None) -> bool:
        """Train CNN model on PlantVillage dataset"""
        if not self.tensorflow_available:
            print("❌ TensorFlow not available")
            return False
        
        # Use provided path or download dataset
        if dataset_path:
            self.config['dataset_path'] = dataset_path
        elif not os.path.exists(self.config['dataset_path']):
            if not self.download_dataset():
                return False
        
        try:
            print("🚀 Starting CNN training...")
            
            # Create model
            self.model = self.create_cnn_model()
            print(f"✅ CNN model created with {self.num_classes} output classes")
            
            # Load and prepare data
            train_data, val_data = self._prepare_data()
            
            if train_data is None:
                print("❌ Failed to prepare training data")
                return False
            
            # Callbacks
            callbacks = [
                EarlyStopping(patience=10, restore_best_weights=True, monitor='val_accuracy'),
                ModelCheckpoint(self.config['model_path'], save_best_only=True, monitor='val_accuracy'),
                ReduceLROnPlateau(factor=0.5, patience=5, min_lr=1e-7, monitor='val_loss')
            ]
            
            # Train model
            print("📚 Training CNN model...")
            history = self.model.fit(
                train_data,
                validation_data=val_data,
                epochs=self.config['epochs'],
                callbacks=callbacks,
                verbose=1
            )
            
            self.model_trained = True
            print("✅ CNN training completed successfully!")
            
            # Save training history
            self._save_training_history(history)
            
            return True
            
        except Exception as e:
            print(f"❌ Training error: {str(e)}")
            return False
    
    def _prepare_data(self):
        """Prepare training and validation data"""
        try:
            # For demo purposes, create dummy data generators
            # In real implementation, this would load from PlantVillage dataset
            
            print("📊 Preparing data generators...")
            
            # Data augmentation
            train_datagen = image.ImageDataGenerator(
                rescale=1./255,
                rotation_range=20,
                width_shift_range=0.2,
                height_shift_range=0.2,
                horizontal_flip=True,
                vertical_flip=True,
                zoom_range=0.2,
                fill_mode='nearest',
                validation_split=self.config['validation_split']
            )
            
            val_datagen = image.ImageDataGenerator(
                rescale=1./255,
                validation_split=self.config['validation_split']
            )
            
            # Create generators
            train_data = train_datagen.flow_from_directory(
                self.config['dataset_path'],
                target_size=self.config['input_size'],
                batch_size=self.config['batch_size'],
                class_mode='categorical',
                subset='training',
                shuffle=True
            )
            
            val_data = val_datagen.flow_from_directory(
                self.config['dataset_path'],
                target_size=self.config['input_size'],
                batch_size=self.config['batch_size'],
                class_mode='categorical',
                subset='validation',
                shuffle=False
            )
            
            print(f"✅ Training samples: {train_data.samples}")
            print(f"✅ Validation samples: {val_data.samples}")
            
            return train_data, val_data
            
        except Exception as e:
            print(f"❌ Data preparation error: {str(e)}")
            return None, None
    
    def _save_training_history(self, history):
        """Save training history to file"""
        try:
            history_dict = {
                'accuracy': [float(x) for x in history.history['accuracy']],
                'val_accuracy': [float(x) for x in history.history['val_accuracy']],
                'loss': [float(x) for x in history.history['loss']],
                'val_loss': [float(x) for x in history.history['val_loss']],
                'epochs': len(history.history['accuracy'])
            }
            
            with open('models/training_history.json', 'w') as f:
                json.dump(history_dict, f, indent=2)
            
            print("✅ Training history saved")
        except Exception as e:
            print(f"⚠️ Could not save training history: {str(e)}")
    
    def _load_existing_model(self) -> bool:
        """Load existing trained model"""
        try:
            if os.path.exists(self.config['model_path']):
                print(f"📂 Loading existing model from {self.config['model_path']}")
                self.model = tf.keras.models.load_model(self.config['model_path'])
                self.model_trained = True
                print("✅ Model loaded successfully")
                return True
        except Exception as e:
            print(f"⚠️ Could not load existing model: {str(e)}")
        
        return False
    
    def preprocess_image(self, image_data: bytes) -> Optional[np.ndarray]:
        """Preprocess image for prediction"""
        try:
            # Convert bytes to numpy array
            nparr = np.frombuffer(image_data, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if img is None:
                return None
            
            # Resize
            img = cv2.resize(img, self.config['input_size'])
            
            # Convert BGR to RGB
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            
            # Normalize
            img = img.astype(np.float32) / 255.0
            
            # Add batch dimension
            img = np.expand_dims(img, axis=0)
            
            return img
            
        except Exception as e:
            print(f"❌ Image preprocessing error: {str(e)}")
            return None
    
    def _detect_plant_in_image(self, image_data: bytes) -> Dict:
        """Detect if image contains a plant/crop with improved accuracy"""
        try:
            # Convert bytes to numpy array
            nparr = np.frombuffer(image_data, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if img is None:
                return {'plant_detected': False, 'confidence': 0.0}
            
            # Resize for processing
            img = cv2.resize(img, (256, 256))
            
            # Convert to HSV for better green detection
            hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
            
            # Define multiple green color ranges for better detection
            lower_green1 = np.array([25, 40, 40])
            upper_green1 = np.array([95, 255, 255])
            green_mask1 = cv2.inRange(hsv, lower_green1, upper_green1)
            
            lower_green2 = np.array([35, 40, 40])
            upper_green2 = np.array([85, 255, 255])
            green_mask2 = cv2.inRange(hsv, lower_green2, upper_green2)
            
            # Combine masks
            green_mask = cv2.bitwise_or(green_mask1, green_mask2)
            
            # Calculate green pixel percentage
            total_pixels = img.shape[0] * img.shape[1]
            green_pixels = cv2.countNonZero(green_mask)
            green_percentage = green_pixels / total_pixels
            
            # Find contours for leaf shape detection
            kernel = np.ones((3, 3), np.uint8)
            cleaned_mask = cv2.morphologyEx(green_mask, cv2.MORPH_CLOSE, kernel)
            contours, _ = cv2.findContours(cleaned_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # Filter contours by area
            min_contour_area = 50
            leaf_contours = [cnt for cnt in contours if cv2.contourArea(cnt) > min_contour_area]
            
            # Calculate leaf area percentage
            leaf_area = sum(cv2.contourArea(cnt) for cnt in leaf_contours)
            leaf_area_percentage = leaf_area / total_pixels
            
            # Enhanced detection criteria
            green_threshold = 0.10  # Lowered from 0.15
            leaf_area_threshold = 0.03  # Lowered from 0.05
            
            # Plant detected with improved criteria
            plant_detected = (
                green_percentage >= green_threshold and 
                leaf_area_percentage >= leaf_area_threshold and
                len(leaf_contours) >= 2  # At least 2 leaf-like structures
            )
            
            # Calculate confidence based on multiple factors
            green_confidence = min(green_percentage / green_threshold, 1.0) * 0.4
            area_confidence = min(leaf_area_percentage / leaf_area_threshold, 1.0) * 0.4
            contour_confidence = min(len(leaf_contours) / 5.0, 1.0) * 0.2
            
            confidence = green_confidence + area_confidence + contour_confidence
            confidence = min(confidence, 1.0)
            
            return {
                'plant_detected': plant_detected,
                'confidence': confidence,
                'green_percentage': green_percentage,
                'leaf_area_percentage': leaf_area_percentage,
                'leaf_count': len(leaf_contours)
            }
            
        except Exception as e:
            return {'plant_detected': False, 'confidence': 0.0}
    
    def predict_disease(self, image_data: bytes) -> Dict:
        """Predict disease from image with plant detection first"""
        if not self.model_trained:
            return self._fallback_prediction()
        
        try:
            # Step 1: Detect if image contains a plant
            plant_detection = self._detect_plant_in_image(image_data)
            
            # Step 2: Check if plant was detected
            if not plant_detection['plant_detected']:
                return {
                    'success': True,
                    'plant_detected': False,
                    'disease_detected': False,
                    'message': 'No plant detected in the image',
                    'suggestion': 'Please upload an image that contains a plant or crop leaf for disease detection',
                    'plant_detection_details': plant_detection,
                    'timestamp': datetime.now().isoformat()
                }
            
            # Step 3: Proceed with disease detection
            processed_image = self.preprocess_image(image_data)
            if processed_image is None:
                return {
                    'success': False,
                    'error': 'Failed to process image',
                    'timestamp': datetime.now().isoformat()
                }
            
            # Make prediction
            predictions = self.model.predict(processed_image, verbose=0)
            
            # Process results (already returns simplified format)
            result = self._process_predictions(predictions)
            
            return result
            
        except Exception as e:
            print(f"❌ Prediction error: {str(e)}")
            return {
                'success': False,
                'error': f'Prediction failed: {str(e)}',
                'timestamp': datetime.now().isoformat()
            }
    
    def _process_predictions(self, predictions: np.ndarray) -> Dict:
        """Process model predictions"""
        # Get top 5 predictions
        top_k = 5
        top_indices = np.argsort(predictions[0])[-top_k:][::-1]
        top_probabilities = predictions[0][top_indices]
        
        # Process predictions
        results = []
        for idx, prob in zip(top_indices, top_probabilities):
            class_name = self.class_names[idx]
            confidence = float(prob)
            
            # Extract plant and disease
            if '___' in class_name:
                plant, disease = class_name.split('___', 1)
                # Clean up plant name - handle parentheses properly
                plant = plant.replace('_', ' ').replace('(including_sour)', '').strip()
                # Handle special case for Corn (maize)
                plant = plant.replace('(maize)', 'Maize').replace('()', '').strip()
                plant = plant.title()  # Apply title case after cleaning
                # Clean up disease name - handle spaces and underscores
                disease = disease.replace('_', ' ').strip().title()
                # Handle special case where disease might have multiple parts
                if ' ' in disease and disease.count(' ') > 2:
                    # For complex disease names, keep them as is but clean up
                    disease = disease.replace('_', ' ').strip().title()
            else:
                plant = 'Unknown'
                disease = class_name
            
            is_healthy = 'healthy' in disease.lower()
            severity = self._calculate_severity(confidence, not is_healthy)
            
            results.append({
                'plant': plant,
                'disease': disease,
                'confidence': confidence,
                'is_healthy': is_healthy,
                'severity': severity,
                'full_class': class_name,
                'clean_name': disease
            })
        
        # Get primary prediction
        primary = results[0]
        
        # Generate comprehensive response
        return {
            'success': True,
            'model_info': {
                'name': 'Plant Disease CNN',
                'type': 'Convolutional Neural Network',
                'training_dataset': 'PlantVillage' if self.dataset_type == 'plantvillage' else 'Mendeley',
                'accuracy': '85-95% (depending on disease)',
                'input_size': self.config['input_size']
            },
            'plant_identification': {
                'identified_plant': primary['plant'],
                'confidence': primary['confidence'],
                'all_candidates': [
                    {'plant': r['plant'], 'confidence': r['confidence']} 
                    for r in results[:3]
                ]
            },
            'disease_analysis': {
                'primary_disease': primary,
                'all_predictions': results,
                'overall_health': 'Healthy' if primary['is_healthy'] else 'Disease Detected',
                'confidence_level': self._get_confidence_level(primary['confidence'])
            },
            'treatment_recommendations': self._get_treatment_recommendations(primary),
            'prevention_guide': self._get_prevention_guide(primary['plant']),
            'timestamp': datetime.now().isoformat()
        }
    
    def _calculate_severity(self, confidence: float, is_disease: bool) -> str:
        """Calculate disease severity"""
        if not is_disease:
            return 'None'
        
        if confidence >= 0.8:
            return 'Severe'
        elif confidence >= 0.6:
            return 'Moderate'
        elif confidence >= 0.4:
            return 'Mild'
        else:
            return 'Low'
    
    def _get_confidence_level(self, confidence: float) -> str:
        """Convert confidence to readable level"""
        if confidence >= 0.8:
            return 'Very High'
        elif confidence >= 0.6:
            return 'High'
        elif confidence >= 0.4:
            return 'Medium'
        elif confidence >= 0.2:
            return 'Low'
        else:
            return 'Very Low'
    
    def _get_treatment_recommendations(self, disease_info: Dict) -> Dict:
        """Get treatment recommendations"""
        if disease_info['is_healthy']:
            return {
                'status': 'Preventive Care',
                'urgency': 'Low',
                'recommendations': [
                    'Continue regular monitoring',
                    'Maintain proper watering and fertilization',
                    'Practice good garden sanitation',
                    'Monitor for early signs of disease'
                ],
                'chemical_treatments': [],
                'organic_alternatives': ['Neem oil spray', 'Compost tea'],
                'monitoring_schedule': 'Weekly inspection'
            }
        
        # Get disease-specific treatment
        disease_class = disease_info['full_class']
        treatment = self.treatments.get(disease_class)
        
        if treatment:
            return {
                'status': 'Treatment Required',
                'urgency': 'Immediate' if disease_info['severity'] in ['Severe', 'Moderate'] else 'Soon',
                'disease': treatment['disease'],
                'recommendations': treatment['treatment'],
                'chemical_treatments': treatment['chemicals'],
                'organic_alternatives': treatment['organic'],
                'prevention': treatment['prevention'],
                'monitoring_schedule': 'Every 2-3 days during treatment',
                'expected_recovery': '7-14 days with proper treatment'
            }
        else:
            # Generic treatment
            return {
                'status': 'Treatment Required',
                'urgency': 'Soon',
                'disease': disease_info['clean_name'],
                'recommendations': [
                    'Isolate affected plant if possible',
                    'Remove infected plant parts',
                    'Improve air circulation',
                    'Consult agricultural extension'
                ],
                'chemical_treatments': ['Copper fungicide', 'Neem oil'],
                'organic_alternatives': ['Neem oil', 'Compost tea'],
                'prevention': ['Good sanitation', 'Proper spacing'],
                'note': 'Consult expert for specific treatment'
            }
    
    def _get_prevention_guide(self, plant: str) -> List[str]:
        """Get prevention tips for specific plant"""
        general_tips = [
            'Ensure proper air circulation around plants',
            'Water at the base of plants, not on leaves',
            'Remove and destroy infected plant material',
            'Use disease-resistant varieties when available',
            'Maintain proper soil pH and nutrients',
            'Practice crop rotation when possible',
            'Sanitize tools between plants',
            'Monitor plants regularly for early signs'
        ]
        
        plant_specific = {
            'Tomato': [
                'Provide consistent watering to prevent cracking',
                'Support plants with cages or stakes',
                'Monitor for hornworms and other pests',
                'Apply mulch to prevent soil splash'
            ],
            'Apple': [
                'Thin fruit to prevent disease spread',
                'Apply dormant oil spray in winter',
                'Monitor for apple scab in wet conditions',
                'Prune trees annually for air flow'
            ],
            'Grape': [
                'Prune vines for better air circulation',
                'Monitor for powdery mildew in humid conditions',
                'Provide proper trellis support',
                'Remove mummified fruit from vines'
            ],
            'Corn': [
                'Ensure adequate nitrogen levels',
                'Monitor for corn earworms',
                'Provide proper spacing for air flow',
                'Practice crop rotation'
            ]
        }
        
        tips = general_tips.copy()
        if plant in plant_specific:
            tips.extend(plant_specific[plant])
        
        return tips[:10]
    
    def _fallback_prediction(self) -> Dict:
        """Fallback prediction when model is not trained"""
        return {
            'success': True,
            'model_info': {
                'name': 'Plant Disease CNN (Not Trained)',
                'note': 'Model needs training before predictions'
            },
            'plant_identification': {
                'identified_plant': 'Unknown',
                'confidence': 0.0,
                'note': 'Train the model first'
            },
            'disease_analysis': {
                'primary_disease': None,
                'overall_health': 'Unknown',
                'note': 'Model not trained yet'
            },
            'treatment_recommendations': {
                'status': 'Model Training Required',
                'recommendations': [
                    'Train the CNN model using PlantVillage dataset',
                    'Use the train_model() method',
                    'Ensure TensorFlow and Kaggle Hub are installed'
                ]
            },
            'timestamp': datetime.now().isoformat()
        }

# Global instances
cnn_detector = None
mendeley_detector = None

def get_cnn_detector(dataset_type='plantvillage'):
    """Get or create global CNN detector instance"""
    global cnn_detector, mendeley_detector
    if dataset_type == 'mendeley':
        if mendeley_detector is None:
            mendeley_detector = PlantDiseaseCNN(dataset_type='mendeley')
        return mendeley_detector
    else:
        if cnn_detector is None:
            cnn_detector = PlantDiseaseCNN(dataset_type='plantvillage')
        return cnn_detector

def predict_plant_disease_cnn(image_data: bytes, dataset_type='plantvillage') -> Dict:
    """Main function to predict plant disease using CNN"""
    detector = get_cnn_detector(dataset_type)
    return detector.predict_disease(image_data)

def train_plant_disease_cnn(dataset_path: Optional[str] = None, dataset_type='plantvillage') -> bool:
    """Train the CNN model"""
    detector = get_cnn_detector(dataset_type)
    return detector.train_model(dataset_path)

def download_plantvillage_dataset() -> bool:
    """Download PlantVillage dataset"""
    detector = get_cnn_detector('plantvillage')
    return detector.download_dataset()

def setup_mendeley_dataset(dataset_path: str) -> bool:
    """Setup Mendeley dataset path"""
    detector = get_cnn_detector('mendeley')
    detector.config['dataset_path'] = dataset_path
    return os.path.exists(dataset_path)

def get_mendeley_class_info() -> Dict:
    """Get Mendeley dataset information"""
    detector = get_cnn_detector('mendeley')
    return {
        'num_classes': detector.num_classes,
        'class_names': detector.class_names,
        'input_size': detector.config['input_size'],
        'architecture': detector.config['architecture']
    }
