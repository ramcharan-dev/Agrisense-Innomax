import tensorflow as tf
from tensorflow.keras import layers, models, regularizers
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping, ReduceLROnPlateau
import numpy as np

class LeafDiseaseCNN:
    """
    9-layer Deep Convolutional Neural Network for plant leaf disease detection
    Based on the architecture described in the research paper
    """
    
    def __init__(self, input_shape=(256, 256, 3), num_classes=39):
        """
        Initialize the CNN model
        
        Args:
            input_shape: Tuple specifying input image dimensions (height, width, channels)
            num_classes: Number of disease classes (39 for this dataset)
        """
        self.input_shape = input_shape
        self.num_classes = num_classes
        self.model = self._build_model()
        
    def _build_model(self):
        """
        Build the 9-layer CNN architecture
        
        Architecture:
        Layer 1: Conv2D + ReLU + MaxPooling
        Layer 2: Conv2D + ReLU + MaxPooling  
        Layer 3: Conv2D + ReLU + MaxPooling
        Layer 4: Conv2D + ReLU + MaxPooling
        Layer 5: Conv2D + ReLU + MaxPooling
        Layer 6: Conv2D + ReLU + MaxPooling
        Layer 7: Conv2D + ReLU + MaxPooling
        Layer 8: Dense + ReLU + Dropout
        Layer 9: Dense + Softmax (Output)
        """
        model = models.Sequential([
            # Layer 1: Conv2D + ReLU + MaxPooling
            layers.Conv2D(32, (3, 3), activation='relu', padding='same', 
                         input_shape=self.input_shape,
                         kernel_regularizer=regularizers.l2(0.001)),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            
            # Layer 2: Conv2D + ReLU + MaxPooling
            layers.Conv2D(64, (3, 3), activation='relu', padding='same',
                         kernel_regularizer=regularizers.l2(0.001)),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            
            # Layer 3: Conv2D + ReLU + MaxPooling
            layers.Conv2D(128, (3, 3), activation='relu', padding='same',
                         kernel_regularizer=regularizers.l2(0.001)),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            
            # Layer 4: Conv2D + ReLU + MaxPooling
            layers.Conv2D(256, (3, 3), activation='relu', padding='same',
                         kernel_regularizer=regularizers.l2(0.001)),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            
            # Layer 5: Conv2D + ReLU + MaxPooling
            layers.Conv2D(512, (3, 3), activation='relu', padding='same',
                         kernel_regularizer=regularizers.l2(0.001)),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            
            # Layer 6: Conv2D + ReLU + MaxPooling
            layers.Conv2D(512, (3, 3), activation='relu', padding='same',
                         kernel_regularizer=regularizers.l2(0.001)),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            
            # Layer 7: Conv2D + ReLU + MaxPooling
            layers.Conv2D(1024, (3, 3), activation='relu', padding='same',
                         kernel_regularizer=regularizers.l2(0.001)),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            
            # Flatten and Dense layers
            layers.Flatten(),
            
            # Layer 8: Dense + ReLU + Dropout
            layers.Dense(1024, activation='relu',
                        kernel_regularizer=regularizers.l2(0.001)),
            layers.BatchNormalization(),
            layers.Dropout(0.5),
            
            # Layer 9: Dense + Softmax (Output)
            layers.Dense(self.num_classes, activation='softmax')
        ])
        
        # Compile the model
        model.compile(
            optimizer=Adam(learning_rate=0.001),
            loss='categorical_crossentropy',
            metrics=['accuracy', 'top_5_accuracy']
        )
        
        return model
    
    def get_model_summary(self):
        """Print model architecture summary"""
        self.model.summary()
        
    def get_callbacks(self, model_path='best_model.h5'):
        """
        Get training callbacks
        
        Args:
            model_path: Path to save the best model
            
        Returns:
            List of Keras callbacks
        """
        callbacks = [
            ModelCheckpoint(
                model_path,
                monitor='val_accuracy',
                save_best_only=True,
                mode='max',
                verbose=1
            ),
            EarlyStopping(
                monitor='val_accuracy',
                patience=10,
                restore_best_weights=True,
                verbose=1
            ),
            ReduceLROnPlateau(
                monitor='val_accuracy',
                factor=0.2,
                patience=5,
                min_lr=1e-7,
                verbose=1
            )
        ]
        return callbacks
    
    def train(self, train_generator, val_generator, epochs=50, model_path='best_model.h5'):
        """
        Train the model
        
        Args:
            train_generator: Training data generator
            val_generator: Validation data generator
            epochs: Number of training epochs
            model_path: Path to save the best model
            
        Returns:
            Training history
        """
        callbacks = self.get_callbacks(model_path)
        
        history = self.model.fit(
            train_generator,
            epochs=epochs,
            validation_data=val_generator,
            callbacks=callbacks,
            verbose=1
        )
        
        return history
    
    def evaluate(self, test_generator):
        """
        Evaluate the model on test data
        
        Args:
            test_generator: Test data generator
            
        Returns:
            Dictionary with evaluation metrics
        """
        results = self.model.evaluate(test_generator, verbose=1)
        metrics = dict(zip(self.model.metrics_names, results))
        
        return metrics
    
    def predict(self, image):
        """
        Make prediction on a single image
        
        Args:
            image: Preprocessed image array
            
        Returns:
            Prediction probabilities array
        """
        # Add batch dimension if needed
        if len(image.shape) == 3:
            image = np.expand_dims(image, axis=0)
            
        predictions = self.model.predict(image)
        return predictions
    
    def load_weights(self, weights_path):
        """
        Load pre-trained weights
        
        Args:
            weights_path: Path to weights file
        """
        self.model.load_weights(weights_path)
        
    def save_weights(self, weights_path):
        """
        Save model weights
        
        Args:
            weights_path: Path to save weights
        """
        self.model.save_weights(weights_path)


# Class labels for the 39 disease categories
CLASS_LABELS = [
    'Apple_scab', 'Apple_black_rot', 'Apple_cedar_apple_rust', 'Apple_healthy',
    'Background_without_leaves', 'Blueberry_healthy', 'Cherry_powdery_mildew',
    'Cherry_healthy', 'Corn_gray_leaf_spot', 'Corn_common_rust',
    'Corn_northern_leaf_blight', 'Corn_healthy', 'Grape_black_rot',
    'Grape_black_measles', 'Grape_leaf_blight', 'Grape_healthy',
    'Orange_haunglongbing', 'Peach_bacterial_spot', 'Peach_healthy',
    'Pepper_bacterial_spot', 'Pepper_healthy', 'Potato_early_blight',
    'Potato_healthy', 'Potato_late_blight', 'Raspberry_healthy',
    'Soybean_healthy', 'Squash_powdery_mildew', 'Strawberry_healthy',
    'Strawberry_leaf_scorch', 'Tomato_bacterial_spot', 'Tomato_early_blight',
    'Tomato_healthy', 'Tomato_late_blight', 'Tomato_leaf_mold',
    'Tomato_septoria_leaf_spot', 'Tomato_spider_mites_two-spotted_spider_mite',
    'Tomato_target_spot', 'Tomato_mosaic_virus', 'Tomato_yellow_leaf_curl_virus'
]


def get_class_names():
    """Get list of class names"""
    return CLASS_LABELS


def get_class_index(class_name):
    """
    Get index of a specific class name
    
    Args:
        class_name: Name of the class
        
    Returns:
        Index of the class
    """
    try:
        return CLASS_LABELS.index(class_name)
    except ValueError:
        raise ValueError(f"Class '{class_name}' not found in class labels")
