"""
Training script for Crop Growth Stage Detection Model
CNN with Transfer Learning (MobileNet/EfficientNet)
"""
import numpy as np
import pandas as pd
import tensorflow as tf
from tensorflow.keras import layers, models, optimizers, callbacks
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
import os
import sys
import logging
from datetime import datetime
import json
import cv2
from PIL import Image
import matplotlib.pyplot as plt

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.ml_models.crop_stage_detector import CropStageDetector
from app.config import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CropStageTrainer:
    def __init__(self):
        self.model = None
        self.stage_names = []
        self.num_stages = 0
        self.input_shape = (224, 224, 3)
        self.batch_size = 32
        self.epochs = 40
        self.data_dir = os.path.join(settings.DATA_PATH, 'crop_stage_images')
        
        # Crop growth stages with typical DAS ranges
        self.stage_info = {
            'germination': {'das_range': (0, 10), 'description': 'Seed germination and emergence'},
            'seedling': {'das_range': (10, 25), 'description': 'Early seedling development'},
            'vegetative': {'das_range': (25, 45), 'description': 'Active vegetative growth'},
            'tillering': {'das_range': (45, 60), 'description': 'Tiller formation (rice/cereals)'},
            'flowering': {'das_range': (60, 75), 'description': 'Flowering and panicle initiation'},
            'grain_filling': {'das_range': (75, 90), 'description': 'Grain development and filling'},
            'maturity': {'das_range': (90, 120), 'description': 'Crop maturity and harvest ready'}
        }
        
    def prepare_dataset(self):
        """Prepare crop stage image dataset"""
        try:
            # Check if data directory exists
            if not os.path.exists(self.data_dir):
                logger.info("Data directory not found, creating synthetic dataset...")
                self.create_synthetic_dataset()
            
            # Load and organize data
            self.stage_names = self.get_stage_names()
            self.num_stages = len(self.stage_names)
            
            logger.info(f"Found {self.num_stages} growth stages: {self.stage_names}")
            
            # Create data generators with stage-appropriate augmentation
            train_datagen = ImageDataGenerator(
                rescale=1./255,
                rotation_range=15,
                width_shift_range=0.1,
                height_shift_range=0.1,
                horizontal_flip=True,
                zoom_range=0.1,
                brightness_range=[0.9, 1.1],
                fill_mode='nearest',
                validation_split=0.2
            )
            
            val_datagen = ImageDataGenerator(
                rescale=1./255,
                validation_split=0.2
            )
            
            # Load training data
            self.train_generator = train_datagen.flow_from_directory(
                self.data_dir,
                target_size=(224, 224),
                batch_size=self.batch_size,
                class_mode='categorical',
                subset='training',
                shuffle=True
            )
            
            # Load validation data
            self.validation_generator = val_datagen.flow_from_directory(
                self.data_dir,
                target_size=(224, 224),
                batch_size=self.batch_size,
                class_mode='categorical',
                subset='validation',
                shuffle=False
            )
            
            logger.info(f"Training samples: {self.train_generator.samples}")
            logger.info(f"Validation samples: {self.validation_generator.samples}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error preparing dataset: {str(e)}")
            return False
    
    def create_synthetic_dataset(self):
        """Create synthetic crop stage dataset for demonstration"""
        # Create directory structure
        os.makedirs(self.data_dir, exist_ok=True)
        
        # Create directories for each growth stage
        for stage in self.stage_info.keys():
            stage_dir = os.path.join(self.data_dir, stage)
            os.makedirs(stage_dir, exist_ok=True)
            
            # Generate synthetic images for each stage
            num_images = 80  # Generate 80 images per stage
            
            for i in range(num_images):
                # Create synthetic crop image based on stage
                image = self.generate_synthetic_crop_image(stage, i)
                
                # Save image
                image_path = os.path.join(stage_dir, f"{stage}_{i:03d}.jpg")
                image.save(image_path)
        
        logger.info(f"Created synthetic dataset with {len(self.stage_info)} growth stages")
    
    def generate_synthetic_crop_image(self, stage, image_index):
        """Generate synthetic crop image based on growth stage"""
        # Create base image
        width, height = 224, 224
        image = Image.new('RGB', (width, height), color='brown')  # Soil background
        pixels = np.array(image)
        
        # Add soil texture
        for i in range(width):
            for j in range(height):
                # Brown soil with variation
                soil_brown = int(139 + np.random.randint(-20, 20))
                pixels[j, i] = [soil_brown, soil_brown - 20, soil_brown - 40]
        
        # Add crop features based on stage
        if stage == 'germination':
            # Small shoots emerging
            self.add_germination_features(pixels, image_index)
        elif stage == 'seedling':
            # Small seedlings
            self.add_seedling_features(pixels, image_index)
        elif stage == 'vegetative':
            # Lush green vegetation
            self.add_vegetative_features(pixels, image_index)
        elif stage == 'tillering':
            # Multiple tillers
            self.add_tillering_features(pixels, image_index)
        elif stage == 'flowering':
            # Flowering panicles
            self.add_flowering_features(pixels, image_index)
        elif stage == 'grain_filling':
            # Developing grains
            self.add_grain_filling_features(pixels, image_index)
        elif stage == 'maturity':
            # Golden mature crop
            self.add_maturity_features(pixels, image_index)
        
        return Image.fromarray(pixels)
    
    def add_germination_features(self, pixels, image_index):
        """Add germination stage features"""
        height, width = pixels.shape[:2]
        
        # Add small green shoots
        num_shoots = np.random.randint(3, 8)
        
        for _ in range(num_shoots):
            x = np.random.randint(20, width - 20)
            y = np.random.randint(height - 80, height - 20)
            
            # Small green shoot
            for i in range(max(0, x - 2), min(width, x + 2)):
                for j in range(max(0, y - 10), min(height, y)):
                    pixels[j, i] = [50, 150, 50]
    
    def add_seedling_features(self, pixels, image_index):
        """Add seedling stage features"""
        height, width = pixels.shape[:2]
        
        # Add small seedlings
        num_seedlings = np.random.randint(5, 12)
        
        for _ in range(num_seedlings):
            x = np.random.randint(10, width - 10)
            y = np.random.randint(height - 100, height - 10)
            
            # Small seedling with leaves
            for i in range(max(0, x - 3), min(width, x + 3)):
                for j in range(max(0, y - 20), min(height, y)):
                    pixels[j, i] = [50, 180, 50]
            
            # Add small leaves
            leaf_x = x + np.random.randint(-5, 5)
            leaf_y = y - np.random.randint(5, 15)
            for i in range(max(0, leaf_x - 4), min(width, leaf_x + 4)):
                for j in range(max(0, leaf_y - 2), min(height, leaf_y + 2)):
                    pixels[j, i] = [60, 200, 60]
    
    def add_vegetative_features(self, pixels, image_index):
        """Add vegetative stage features"""
        height, width = pixels.shape[:2]
        
        # Add lush green vegetation covering most of the image
        for i in range(width):
            for j in range(height):
                if j < height - 30:  # Leave some soil at bottom
                    # Dense green vegetation
                    green_value = int(120 + np.random.randint(-30, 30))
                    pixels[j, i] = [50, green_value, 50]
        
        # Add some texture and variation
        for i in range(width):
            for j in range(height):
                if np.random.random() < 0.1:
                    # Darker green patches
                    pixels[j, i] = [40, 100, 40]
    
    def add_tillering_features(self, pixels, image_index):
        """Add tillering stage features"""
        height, width = pixels.shape[:2]
        
        # Start with vegetative growth
        self.add_vegetative_features(pixels, image_index)
        
        # Add multiple tillers (stems)
        num_tillers = np.random.randint(8, 15)
        
        for _ in range(num_tillers):
            x = np.random.randint(10, width - 10)
            
            # Vertical tiller
            for j in range(height - 60, height - 10):
                pixels[j, x] = [60, 150, 60]
                pixels[j, x + 1] = [60, 150, 60]
                pixels[j, x - 1] = [60, 150, 60]
    
    def add_flowering_features(self, pixels, image_index):
        """Add flowering stage features"""
        height, width = pixels.shape[:2]
        
        # Start with vegetative growth
        self.add_vegetative_features(pixels, image_index)
        
        # Add flowering panicles
        num_panicles = np.random.randint(5, 10)
        
        for _ in range(num_panicles):
            x = np.random.randint(20, width - 20)
            y = np.random.randint(20, height - 60)
            
            # Flowering panicle (white/light yellow)
            for i in range(max(0, x - 8), min(width, x + 8)):
                for j in range(max(0, y - 8), min(height, y + 8)):
                    if np.sqrt((i - x)**2 + (j - y)**2) <= 8:
                        pixels[j, i] = [255, 255, 200]  # Light yellow/white
    
    def add_grain_filling_features(self, pixels, image_index):
        """Add grain filling stage features"""
        height, width = pixels.shape[:2]
        
        # Start with vegetative growth
        self.add_vegetative_features(pixels, image_index)
        
        # Add developing grains (golden color)
        num_grains = np.random.randint(20, 40)
        
        for _ in range(num_grains):
            x = np.random.randint(10, width - 10)
            y = np.random.randint(20, height - 40)
            
            # Golden grain
            for i in range(max(0, x - 3), min(width, x + 3)):
                for j in range(max(0, y - 3), min(height, y + 3)):
                    if np.sqrt((i - x)**2 + (j - y)**2) <= 3:
                        pixels[j, i] = [255, 215, 0]  # Gold
    
    def add_maturity_features(self, pixels, image_index):
        """Add maturity stage features"""
        height, width = pixels.shape[:2]
        
        # Golden mature crop
        for i in range(width):
            for j in range(height):
                if j < height - 20:  # Leave some soil at bottom
                    # Golden mature crop
                    gold_value = int(200 + np.random.randint(-30, 30))
                    pixels[j, i] = [gold_value, gold_value - 40, 0]
        
        # Add some brown/dry patches
        for i in range(width):
            for j in range(height):
                if np.random.random() < 0.15:
                    pixels[j, i] = [139, 69, 19]  # Brown
    
    def get_stage_names(self):
        """Get stage names from data directory"""
        stages = []
        for item in os.listdir(self.data_dir):
            if os.path.isdir(os.path.join(self.data_dir, item)):
                stages.append(item)
        return sorted(stages)
    
    def build_model(self):
        """Build CNN model with transfer learning"""
        try:
            # Use MobileNetV2 as base model (lighter than EfficientNet)
            base_model = tf.keras.applications.MobileNetV2(
                input_shape=self.input_shape,
                include_top=False,
                weights='imagenet'
            )
            
            # Freeze base model
            base_model.trainable = False
            
            # Build custom model
            inputs = layers.Input(shape=self.input_shape)
            
            # Data augmentation
            x = layers.RandomFlip('horizontal')(inputs)
            x = layers.RandomRotation(0.1)(x)
            x = layers.RandomZoom(0.1)(x)
            
            # Preprocessing for MobileNetV2
            x = tf.keras.applications.mobilenet_v2.preprocess_input(x)
            
            # Base model
            x = base_model(x, training=False)
            
            # Global pooling
            x = layers.GlobalAveragePooling2D()(x)
            
            # Dropout
            x = layers.Dropout(0.3)(x)
            
            # Dense layers
            x = layers.Dense(128, activation='relu')(x)
            x = layers.Dropout(0.2)(x)
            x = layers.Dense(64, activation='relu')(x)
            x = layers.Dropout(0.1)(x)
            
            # Output layer
            outputs = layers.Dense(self.num_stages, activation='softmax')(x)
            
            # Create model
            self.model = models.Model(inputs, outputs)
            
            # Compile model
            self.model.compile(
                optimizer=optimizers.Adam(learning_rate=0.001),
                loss='categorical_crossentropy',
                metrics=['accuracy', 'top_k_categorical_accuracy']
            )
            
            logger.info("Model built successfully")
            logger.info(f"Total parameters: {self.model.count_params():,}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error building model: {str(e)}")
            return False
    
    def train_model(self):
        """Train the crop stage detection model"""
        try:
            # Callbacks
            callbacks_list = [
                callbacks.EarlyStopping(
                    monitor='val_accuracy',
                    patience=8,
                    restore_best_weights=True
                ),
                callbacks.ReduceLROnPlateau(
                    monitor='val_loss',
                    factor=0.2,
                    patience=4,
                    min_lr=1e-7
                ),
                callbacks.ModelCheckpoint(
                    filepath=os.path.join(settings.MODELS_PATH, 'crop_stage_detector_best.h5'),
                    monitor='val_accuracy',
                    save_best_only=True,
                    save_weights_only=False
                )
            ]
            
            # Train model
            logger.info(f"Starting training for {self.epochs} epochs...")
            
            history = self.model.fit(
                self.train_generator,
                epochs=self.epochs,
                validation_data=self.validation_generator,
                callbacks=callbacks_list,
                verbose=1
            )
            
            # Plot training history
            self.plot_training_history(history)
            
            return history
            
        except Exception as e:
            logger.error(f"Error training model: {str(e)}")
            return None
    
    def plot_training_history(self, history):
        """Plot training history"""
        try:
            # Create plots directory
            plots_dir = os.path.join(settings.DATA_PATH, 'plots')
            os.makedirs(plots_dir, exist_ok=True)
            
            # Plot accuracy
            plt.figure(figsize=(12, 4))
            
            plt.subplot(1, 2, 1)
            plt.plot(history.history['accuracy'], label='Training Accuracy')
            plt.plot(history.history['val_accuracy'], label='Validation Accuracy')
            plt.title('Model Accuracy')
            plt.xlabel('Epoch')
            plt.ylabel('Accuracy')
            plt.legend()
            
            # Plot loss
            plt.subplot(1, 2, 2)
            plt.plot(history.history['loss'], label='Training Loss')
            plt.plot(history.history['val_loss'], label='Validation Loss')
            plt.title('Model Loss')
            plt.xlabel('Epoch')
            plt.ylabel('Loss')
            plt.legend()
            
            # Save plot
            plot_path = os.path.join(plots_dir, 'crop_stage_training_history.png')
            plt.savefig(plot_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            logger.info(f"Training history plot saved to {plot_path}")
            
        except Exception as e:
            logger.error(f"Error plotting training history: {str(e)}")
    
    def evaluate_model(self):
        """Evaluate trained model"""
        try:
            logger.info("Evaluating model...")
            
            # Evaluate on validation set
            val_loss, val_accuracy, val_top_k_accuracy = self.model.evaluate(
                self.validation_generator,
                verbose=0
            )
            
            logger.info(f"Validation Loss: {val_loss:.4f}")
            logger.info(f"Validation Accuracy: {val_accuracy:.4f}")
            logger.info(f"Validation Top-5 Accuracy: {val_top_k_accuracy:.4f}")
            
            # Generate predictions
            y_pred = self.model.predict(self.validation_generator)
            y_pred_classes = np.argmax(y_pred, axis=1)
            y_true = self.validation_generator.classes
            
            # Classification report
            report = classification_report(
                y_true, y_pred_classes, 
                target_names=self.stage_names,
                output_dict=True
            )
            
            # Print per-stage metrics
            logger.info("\nPer-Stage Performance:")
            for stage_name in self.stage_names:
                if stage_name in report:
                    precision = report[stage_name]['precision']
                    recall = report[stage_name]['recall']
                    f1 = report[stage_name]['f1-score']
                    support = report[stage_name]['support']
                    logger.info(f"{stage_name}: P={precision:.3f}, R={recall:.3f}, F1={f1:.3f}, Support={support}")
            
            # Overall metrics
            overall_metrics = {
                'val_loss': val_loss,
                'val_accuracy': val_accuracy,
                'val_top_k_accuracy': val_top_k_accuracy,
                'macro_avg_precision': report['macro avg']['precision'],
                'macro_avg_recall': report['macro avg']['recall'],
                'macro_avg_f1': report['macro avg']['f1-score'],
                'weighted_avg_precision': report['weighted avg']['precision'],
                'weighted_avg_recall': report['weighted avg']['recall'],
                'weighted_avg_f1': report['weighted avg']['f1-score']
            }
            
            return overall_metrics, report
            
        except Exception as e:
            logger.error(f"Error evaluating model: {str(e)}")
            return None, None
    
    def save_model(self):
        """Save trained model and metadata"""
        try:
            # Create models directory
            models_dir = settings.MODELS_PATH
            os.makedirs(models_dir, exist_ok=True)
            
            # Save model
            model_path = os.path.join(models_dir, 'crop_stage_model.h5')
            self.model.save(model_path)
            
            # Save stage names and info
            stage_data = {
                'stage_names': self.stage_names,
                'stage_info': self.stage_info
            }
            stage_names_path = os.path.join(models_dir, 'crop_stage_info.json')
            with open(stage_names_path, 'w') as f:
                json.dump(stage_data, f, indent=2)
            
            # Save metadata
            metadata = {
                'model_version': '2.0.0',
                'training_date': datetime.now().isoformat(),
                'input_shape': self.input_shape,
                'num_stages': self.num_stages,
                'stage_names': self.stage_names,
                'stage_info': self.stage_info,
                'training_samples': self.train_generator.samples,
                'validation_samples': self.validation_generator.samples,
                'batch_size': self.batch_size,
                'epochs': self.epochs
            }
            
            metadata_path = os.path.join(models_dir, 'crop_stage_model_metadata.json')
            with open(metadata_path, 'w') as f:
                json.dump(metadata, f, indent=2)
            
            logger.info(f"Model saved to {model_path}")
            logger.info(f"Stage info saved to {stage_names_path}")
            logger.info(f"Metadata saved to {metadata_path}")
            
            return model_path, metadata_path
            
        except Exception as e:
            logger.error(f"Error saving model: {str(e)}")
            return None, None
    
    def run_training(self):
        """Run complete training pipeline"""
        logger.info("Starting crop stage detector training pipeline...")
        
        # Prepare dataset
        if not self.prepare_dataset():
            logger.error("Failed to prepare dataset")
            return False
        
        # Build model
        if not self.build_model():
            logger.error("Failed to build model")
            return False
        
        # Train model
        history = self.train_model()
        if history is None:
            logger.error("Failed to train model")
            return False
        
        # Evaluate model
        metrics, report = self.evaluate_model()
        if metrics is None:
            logger.error("Failed to evaluate model")
            return False
        
        # Save model
        model_path, metadata_path = self.save_model()
        if model_path is None:
            logger.error("Failed to save model")
            return False
        
        # Print summary
        logger.info("\n" + "="*50)
        logger.info("TRAINING COMPLETED SUCCESSFULLY")
        logger.info("="*50)
        logger.info(f"Model saved to: {model_path}")
        logger.info(f"Metadata saved to: {metadata_path}")
        logger.info(f"\nPerformance Summary:")
        logger.info(f"  Validation Accuracy: {metrics['val_accuracy']:.4f}")
        logger.info(f"  Validation Top-5 Accuracy: {metrics['val_top_k_accuracy']:.4f}")
        logger.info(f"  Macro F1-Score: {metrics['macro_avg_f1']:.4f}")
        logger.info(f"  Weighted F1-Score: {metrics['weighted_avg_f1']:.4f}")
        
        if metrics['val_accuracy'] >= 0.80:
            logger.info("✅ Model meets target accuracy (≥80%)")
        else:
            logger.warning("⚠️ Model below target accuracy (<80%)")
        
        return True


def main():
    """Main training function"""
    trainer = CropStageTrainer()
    success = trainer.run_training()
    
    if success:
        logger.info("Crop stage detector training completed successfully!")
    else:
        logger.error("Crop stage detector training failed!")
        sys.exit(1)


if __name__ == "__main__":
    main()
