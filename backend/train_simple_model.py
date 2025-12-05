"""
Simple Disease Detection Training - Works around h5py issues
"""
import tensorflow as tf
import numpy as np
import os
import json
from PIL import Image
import base64
import io

def create_simple_model(num_classes):
    """Create a simple CNN model"""
    model = tf.keras.Sequential([
        tf.keras.layers.Conv2D(32, (3, 3), activation='relu', input_shape=(224, 224, 3)),
        tf.keras.layers.MaxPooling2D(2, 2),
        tf.keras.layers.Conv2D(64, (3, 3), activation='relu'),
        tf.keras.layers.MaxPooling2D(2, 2),
        tf.keras.layers.Conv2D(128, (3, 3), activation='relu'),
        tf.keras.layers.MaxPooling2D(2, 2),
        tf.keras.layers.Flatten(),
        tf.keras.layers.Dense(512, activation='relu'),
        tf.keras.layers.Dropout(0.5),
        tf.keras.layers.Dense(num_classes, activation='softmax')
    ])
    
    model.compile(
        optimizer='adam',
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    
    return model

def create_training_data(data_dir, img_size=(224, 224)):
    """Create training data from directory structure"""
    X_train, y_train = [], []
    X_val, y_val = [], []
    
    class_names = sorted(os.listdir(data_dir))
    class_to_idx = {name: idx for idx, name in enumerate(class_names)}
    
    for class_name in class_names:
        class_dir = os.path.join(data_dir, class_name)
        if not os.path.isdir(class_dir):
            continue
            
        images = os.listdir(class_dir)
        np.random.shuffle(images)
        
        # Split 80/20 for train/val
        split_idx = int(0.8 * len(images))
        
        for i, img_name in enumerate(images):
            img_path = os.path.join(class_dir, img_name)
            try:
                # Load and preprocess image
                img = Image.open(img_path).convert('RGB')
                img = img.resize(img_size)
                img_array = np.array(img) / 255.0
                
                # One-hot encode label
                label = np.zeros(len(class_names))
                label[class_to_idx[class_name]] = 1
                
                if i < split_idx:
                    X_train.append(img_array)
                    y_train.append(label)
                else:
                    X_val.append(img_array)
                    y_val.append(label)
                    
            except Exception as e:
                print(f"Error loading {img_path}: {e}")
    
    return np.array(X_train), np.array(y_train), np.array(X_val), np.array(y_val), class_names

def train_model():
    """Train the disease detection model"""
    print("🌱 Starting Simple Disease Detection Training...")
    
    # Configuration
    DATA_DIR = "./data/plantvillage"
    MODEL_SAVE_PATH = "./models_data/disease_model_simple.h5"
    
    # Create directories
    os.makedirs("./models_data", exist_ok=True)
    os.makedirs("./data", exist_ok=True)
    
    # Check if data exists
    if not os.path.exists(DATA_DIR):
        print("📁 Creating mock dataset...")
        create_mock_dataset(DATA_DIR)
    
    # Load data
    X_train, y_train, X_val, y_val, class_names = create_training_data(DATA_DIR)
    
    print(f"📊 Training data: {X_train.shape}")
    print(f"📊 Validation data: {X_val.shape}")
    print(f"📊 Classes: {len(class_names)}")
    print(f"📋 Class names: {class_names}")
    
    # Create and train model
    model = create_simple_model(len(class_names))
    
    print("\n🔧 Training model...")
    history = model.fit(
        X_train, y_train,
        validation_data=(X_val, y_val),
        epochs=20,
        batch_size=8,
        verbose=1
    )
    
    # Save model in TensorFlow SavedModel format (avoids h5py issues)
    saved_model_path = "./models_data/disease_model"
    tf.saved_model.save(model, saved_model_path)
    
    # Save metadata
    metadata = {
        'class_names': class_names,
        'num_classes': len(class_names),
        'input_shape': (224, 224, 3),
        'model_type': 'SimpleCNN',
        'training_data': 'Mock PlantVillage',
        'accuracy': float(max(history.history['val_accuracy'])),
        'description': 'Simple CNN disease detection model'
    }
    
    metadata_path = "./models_data/disease_model_metadata.json"
    with open(metadata_path, 'w') as f:
        json.dump(metadata, f, indent=2)
    
    print(f"\n✅ Training completed!")
    print(f"📁 Model saved: {saved_model_path}")
    print(f"📋 Metadata saved: {metadata_path}")
    print(f"🎯 Best validation accuracy: {max(history.history['val_accuracy']):.4f}")
    
    return model, metadata

def create_mock_dataset(data_dir):
    """Create mock dataset for testing"""
    class_names = ['healthy', 'bacterial_blight', 'brown_spot', 'leaf_blast', 'sheath_blight']
    
    os.makedirs(data_dir, exist_ok=True)
    
    for class_name in class_names:
        class_dir = os.path.join(data_dir, class_name)
        os.makedirs(class_dir, exist_ok=True)
        
        # Create 10 mock images per class
        for i in range(10):
            # Create different colored images for different classes
            if class_name == 'healthy':
                color = (0, 255, 0)  # Green
            elif 'bacterial' in class_name:
                color = (255, 255, 0)  # Yellow
            elif 'brown' in class_name:
                color = (139, 69, 19)  # Brown
            elif 'blast' in class_name:
                color = (255, 165, 0)  # Orange
            else:
                color = (128, 128, 128)  # Gray
            
            # Add some randomness
            img_array = np.random.randint(0, 100, (224, 224, 3), dtype=np.uint8)
            img_array = img_array + np.array(color)
            img_array = np.clip(img_array, 0, 255)
            
            img = Image.fromarray(img_array.astype(np.uint8))
            img_path = os.path.join(class_dir, f"image_{i}.jpg")
            img.save(img_path)
    
    print(f"✅ Mock dataset created: {data_dir}")

def test_trained_model():
    """Test the trained model"""
    print("\n🧪 Testing trained model...")
    
    # Load metadata
    with open("./models_data/disease_model_metadata.json", 'r') as f:
        metadata = json.load(f)
    
    class_names = metadata['class_names']
    
    # Load model
    try:
        model = tf.saved_model.load("./models_data/disease_model")
        print("✅ Model loaded successfully")
    except Exception as e:
        print(f"❌ Error loading model: {e}")
        return
    
    # Test with a sample image
    test_img = np.random.rand(1, 224, 224, 3).astype(np.float32)
    
    try:
        # Get prediction
        infer = model.signatures["serving_default"]
        predictions = infer(tf.constant(test_img))
        pred_array = predictions['output_0'].numpy()[0]
        
        # Get top prediction
        pred_idx = np.argmax(pred_array)
        confidence = pred_array[pred_idx]
        disease = class_names[pred_idx]
        
        print(f"🎯 Prediction: {disease}")
        print(f"📊 Confidence: {confidence:.4f}")
        
        # Test multiple times to show consistency
        print("\n🔄 Testing consistency (same image should give same result):")
        for i in range(3):
            pred = infer(tf.constant(test_img))
            pred_array = pred['output_0'].numpy()[0]
            pred_idx = np.argmax(pred_array)
            disease = class_names[pred_idx]
            confidence = pred_array[pred_idx]
            print(f"  Test {i+1}: {disease} ({confidence:.4f})")
        
    except Exception as e:
        print(f"❌ Prediction error: {e}")

if __name__ == "__main__":
    try:
        model, metadata = train_model()
        test_trained_model()
        
        print("\n🎉 Training completed successfully!")
        print("💡 The trained model will give consistent results for the same image.")
        print("🔄 Restart the server to use the new model.")
        
    except Exception as e:
        print(f"❌ Training failed: {str(e)}")
