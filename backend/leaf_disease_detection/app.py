#!/usr/bin/env python3
"""
Flask web server for leaf disease detection
"""

import os
import json
import io
import base64
from flask import Flask, request, jsonify, render_template, send_from_directory
from werkzeug.utils import secure_filename
import numpy as np
from PIL import Image
import cv2

from model import LeafDiseaseCNN, get_class_names
from data_preprocessing import DataPreprocessor

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'

# Create uploads directory if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Global variables for model and preprocessor
model = None
preprocessor = None
class_names = get_class_names()

def load_model():
    """Load the trained model"""
    global model, preprocessor
    try:
        model = LeafDiseaseCNN(num_classes=len(class_names))
        # Try to load pre-trained weights
        model_path = 'best_model.h5'
        if os.path.exists(model_path):
            model.load_weights(model_path)
            print("Model loaded successfully")
        else:
            print("Warning: No pre-trained weights found. Using random weights.")
        
        preprocessor = DataPreprocessor()
        return True
    except Exception as e:
        print(f"Error loading model: {e}")
        return False

def allowed_file(filename):
    """Check if file has allowed extension"""
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'tiff'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def preprocess_image(image_file):
    """Preprocess uploaded image"""
    # Read image
    image_bytes = image_file.read()
    image = Image.open(io.BytesIO(image_bytes))
    
    # Convert to RGB if necessary
    if image.mode != 'RGB':
        image = image.convert('RGB')
    
    # Convert to numpy array
    image_array = np.array(image)
    
    # Resize to target size
    image_resized = cv2.resize(image_array, (256, 256))
    
    # Normalize
    image_normalized = image_resized.astype(np.float32) / 255.0
    
    return image_normalized, image_array

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model_loaded': model is not None,
        'num_classes': len(class_names)
    })

@app.route('/predict', methods=['POST'])
def predict():
    """Predict disease from uploaded image"""
    try:
        # Check if model is loaded
        if model is None:
            return jsonify({'error': 'Model not loaded'}), 500
        
        # Check if file was uploaded
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'File type not allowed'}), 400
        
        # Preprocess image
        image_normalized, original_image = preprocess_image(file)
        
        # Make prediction
        predictions = model.predict(image_normalized)
        predictions = predictions[0]  # Remove batch dimension
        
        # Get top-5 predictions
        top_indices = np.argsort(predictions)[::-1][:5]
        top_predictions = [(class_names[i], float(predictions[i])) for i in top_indices]
        
        # Get overall prediction
        predicted_class = class_names[np.argmax(predictions)]
        confidence = float(np.max(predictions))
        
        # Convert original image to base64 for display
        pil_image = Image.fromarray(original_image)
        buffer = io.BytesIO()
        pil_image.save(buffer, format='JPEG')
        image_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
        
        return jsonify({
            'success': True,
            'predicted_class': predicted_class,
            'confidence': confidence,
            'top_predictions': top_predictions,
            'image_data': image_base64,
            'all_probabilities': {class_names[i]: float(predictions[i]) 
                                for i in range(len(class_names))}
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/predict_url', methods=['POST'])
def predict_from_url():
    """Predict disease from image URL"""
    try:
        data = request.get_json()
        
        if not data or 'image_url' not in data:
            return jsonify({'error': 'No image URL provided'}), 400
        
        image_url = data['image_url']
        
        # Download image from URL
        import urllib.request
        with urllib.request.urlopen(image_url) as response:
            image_data = response.read()
        
        # Create file-like object
        image_file = io.BytesIO(image_data)
        
        # Preprocess and predict (same as file upload)
        image_normalized, original_image = preprocess_image(image_file)
        predictions = model.predict(image_normalized)[0]
        
        # Get results
        top_indices = np.argsort(predictions)[::-1][:5]
        top_predictions = [(class_names[i], float(predictions[i])) for i in top_indices]
        
        predicted_class = class_names[np.argmax(predictions)]
        confidence = float(np.max(predictions))
        
        return jsonify({
            'success': True,
            'predicted_class': predicted_class,
            'confidence': confidence,
            'top_predictions': top_predictions,
            'all_probabilities': {class_names[i]: float(predictions[i]) 
                                for i in range(len(class_names))}
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/classes')
def get_classes():
    """Get list of available classes"""
    return jsonify({
        'classes': class_names,
        'num_classes': len(class_names)
    })

@app.route('/model_info')
def model_info():
    """Get model information"""
    if model is None:
        return jsonify({'error': 'Model not loaded'}), 500
    
    return jsonify({
        'model_loaded': True,
        'input_shape': model.input_shape,
        'num_classes': model.num_classes,
        'classes': class_names
    })

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    """Serve uploaded files"""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__ == '__main__':
    # Load model
    if load_model():
        print("Starting Flask server...")
        print("Server will be available at: http://localhost:8000")
        print("API endpoints:")
        print("  GET  /                 - Main page")
        print("  GET  /health           - Health check")
        print("  POST /predict          - Predict from file upload")
        print("  POST /predict_url      - Predict from image URL")
        print("  GET  /classes          - Get available classes")
        print("  GET  /model_info       - Get model information")
        
        app.run(host='0.0.0.0', port=8000, debug=True)
    else:
        print("Failed to load model. Exiting.")
