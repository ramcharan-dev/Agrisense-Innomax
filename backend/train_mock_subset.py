"""
Train on Mock PlantVillage Subset (Fast Training)
"""
import tensorflow as tf
import numpy as np
import os
import json
from PIL import Image
import io
import base64

# 10 PlantVillage classes for subset
SUBSET_CLASSES = [
    'Tomato___healthy',
    'Tomato___Early_blight', 
    'Tomato___Late_blight',
    'Tomato___Bacterial_spot',
    'Apple___healthy',
    'Apple___Apple_scab',
    'Corn___healthy',
    'Corn___Common_rust',
    'Grape___healthy',
    'Grape___Black_rot'
]

def create_training_data(data_dir):
    """Create training data from mock dataset"""
    X_train, y_train = [], []
    X_val, y_val = [], []
    
    class_to_idx = {name: idx for idx, name in enumerate(SUBSET_CLASSES)}
    
    for class_name in SUBSET_CLASSES:
        class_dir = os.path.join(data_dir, class_name)
        if not os.path.isdir(class_dir):
            continue
            
        images = os.listdir(class_dir)
        np.random.shuffle(images)
        
        # Split 80/20
        split_idx = int(0.8 * len(images))
        
        for i, img_name in enumerate(images):
            img_path = os.path.join(class_dir, img_name)
            try:
                img = Image.open(img_path).convert('RGB')
                img = img.resize((224, 224))
                img_array = np.array(img) / 255.0
                
                # One-hot encode
                label = np.zeros(len(SUBSET_CLASSES))
                label[class_to_idx[class_name]] = 1
                
                if i < split_idx:
                    X_train.append(img_array)
                    y_train.append(label)
                else:
                    X_val.append(img_array)
                    y_val.append(label)
                    
            except Exception as e:
                print(f"Error loading {img_path}: {e}")
    
    return np.array(X_train), np.array(y_train), np.array(X_val), np.array(y_val)

def build_model(num_classes):
    """Build lightweight CNN model"""
    model = tf.keras.Sequential([
        tf.keras.layers.Conv2D(32, (3, 3), activation='relu', input_shape=(224, 224, 3)),
        tf.keras.layers.MaxPooling2D(2, 2),
        tf.keras.layers.Conv2D(64, (3, 3), activation='relu'),
        tf.keras.layers.MaxPooling2D(2, 2),
        tf.keras.layers.Conv2D(128, (3, 3), activation='relu'),
        tf.keras.layers.MaxPooling2D(2, 2),
        tf.keras.layers.Flatten(),
        tf.keras.layers.Dense(256, activation='relu'),
        tf.keras.layers.Dropout(0.5),
        tf.keras.layers.Dense(num_classes, activation='softmax')
    ])
    
    model.compile(
        optimizer='adam',
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    
    return model

def train_mock_subset():
    """Train on mock PlantVillage subset"""
    print("🌱 Training on Mock PlantVillage Subset...")
    
    data_dir = "./data/plantvillage_subset_mock"
    
    # Load data
    X_train, y_train, X_val, y_val = create_training_data(data_dir)
    
    print(f"📊 Training data: {X_train.shape}")
    print(f"📊 Validation data: {X_val.shape}")
    print(f"📊 Classes: {len(SUBSET_CLASSES)}")
    
    # Build and train model
    model = build_model(len(SUBSET_CLASSES))
    
    # Callbacks
    callbacks = [
        tf.keras.callbacks.EarlyStopping(
            monitor='val_accuracy',
            patience=5,
            restore_best_weights=True,
            verbose=1
        )
    ]
    
    # Train
    history = model.fit(
        X_train, y_train,
        validation_data=(X_val, y_val),
        epochs=20,
        batch_size=8,
        callbacks=callbacks,
        verbose=1
    )
    
    # Save model and metadata (use SavedModel format to avoid h5py issues)
    model.save('./models_data/mock_subset_model', save_format='tf')
    
    metadata = {
        'class_names': SUBSET_CLASSES,
        'num_classes': len(SUBSET_CLASSES),
        'input_shape': (224, 224, 3),
        'model_type': 'SimpleCNN',
        'training_data': 'Mock PlantVillage Subset',
        'test_accuracy': float(max(history.history['val_accuracy'])),
        'description': 'CNN model trained on mock PlantVillage subset'
    }
    
    with open('./models_data/mock_subset_metadata.json', 'w') as f:
        json.dump(metadata, f, indent=2)
    
    print(f"\n✅ Mock subset training completed!")
    print(f"📁 Model saved: ./models_data/mock_subset_model")
    print(f"🎯 Best accuracy: {max(history.history['val_accuracy']):.4f}")
    
    return model, metadata

if __name__ == "__main__":
    # Create directories
    os.makedirs("./models_data", exist_ok=True)
    
    print("🚀 Mock PlantVillage Subset Training")
    print("=" * 40)
    print("📊 10 classes")
    print("📦 Simple CNN")
    print("⏱️  ~2-3 minutes")
    print("=" * 40)
    
    try:
        model, metadata = train_mock_subset()
        
        # Test the model
        print("\n🧪 Testing trained model...")
        from app.ml_models.disease_detector import DiseaseDetector
        
        detector = DiseaseDetector('./models_data/mock_subset_model')
        
        # Test image
        test_img = Image.new('RGB', (224, 224), color='green')
        buffer = io.BytesIO()
        test_img.save(buffer, format='PNG')
        img_str = base64.b64encode(buffer.getvalue()).decode()
        
        result = detector.predict(img_str)
        print(f"🎯 Prediction: {result['disease_detected']}")
        print(f"📊 Confidence: {result['confidence_score']}")
        
        # Test consistency
        print("\n🔄 Testing consistency...")
        results = []
        for i in range(3):
            result = detector.predict(img_str)
            results.append(result['disease_detected'])
            print(f"  Test {i+1}: {result['disease_detected']} ({result['confidence_score']:.3f})")
        
        if len(set(results)) == 1:
            print("✅ Consistent results!")
        else:
            print("⚠️  Results vary")
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
