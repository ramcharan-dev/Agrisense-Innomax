#!/usr/bin/env python3
"""
FastAPI web server for leaf disease detection
"""

import os
import io
import base64
from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import numpy as np
from PIL import Image
import cv2
import uvicorn

from model import LeafDiseaseCNN, get_class_names
from data_preprocessing import DataPreprocessor

app = FastAPI(
    title="Leaf Disease Detection API",
    description="API for detecting plant leaf diseases using 9-layer CNN",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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

def preprocess_image(image_bytes):
    """Preprocess uploaded image"""
    # Read image from bytes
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

@app.on_event("startup")
async def startup_event():
    """Load model on startup"""
    success = load_model()
    if not success:
        print("Warning: Failed to load model")

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Leaf Disease Detection API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "classes": "/classes",
            "model_info": "/model_info",
            "predict": "/predict",
            "predict_url": "/predict_url"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "model_loaded": model is not None,
        "num_classes": len(class_names)
    }

@app.post("/predict")
async def predict_image(file: UploadFile = File(...)):
    """Predict disease from uploaded image"""
    try:
        # Check if model is loaded
        if model is None:
            raise HTTPException(status_code=500, detail="Model not loaded")
        
        # Check file type
        if not allowed_file(file.filename):
            raise HTTPException(status_code=400, detail="File type not allowed")
        
        # Read image bytes
        image_bytes = await file.read()
        
        # Preprocess image
        image_normalized, original_image = preprocess_image(image_bytes)
        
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
        
        return {
            "success": True,
            "predicted_class": predicted_class,
            "confidence": confidence,
            "top_predictions": top_predictions,
            "image_data": image_base64,
            "all_probabilities": {class_names[i]: float(predictions[i]) 
                                for i in range(len(class_names))}
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/predict_url")
async def predict_from_url(image_url: str = Form(...)):
    """Predict disease from image URL"""
    try:
        if model is None:
            raise HTTPException(status_code=500, detail="Model not loaded")
        
        # Download image from URL
        import urllib.request
        with urllib.request.urlopen(image_url) as response:
            image_data = response.read()
        
        # Preprocess and predict
        image_normalized, original_image = preprocess_image(image_data)
        predictions = model.predict(image_normalized)[0]
        
        # Get results
        top_indices = np.argsort(predictions)[::-1][:5]
        top_predictions = [(class_names[i], float(predictions[i])) for i in top_indices]
        
        predicted_class = class_names[np.argmax(predictions)]
        confidence = float(np.max(predictions))
        
        return {
            "success": True,
            "predicted_class": predicted_class,
            "confidence": confidence,
            "top_predictions": top_predictions,
            "all_probabilities": {class_names[i]: float(predictions[i]) 
                                for i in range(len(class_names))}
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/classes")
async def get_available_classes():
    """Get list of available classes"""
    return {
        "classes": class_names,
        "num_classes": len(class_names)
    }

@app.get("/model_info")
async def get_model_information():
    """Get model information"""
    if model is None:
        raise HTTPException(status_code=500, detail="Model not loaded")
    
    return {
        "model_loaded": True,
        "input_shape": model.input_shape,
        "num_classes": model.num_classes,
        "classes": class_names
    }

if __name__ == "__main__":
    # Load model
    if load_model():
        print("Starting FastAPI server...")
        print("Server will be available at: http://localhost:8000")
        print("API documentation: http://localhost:8000/docs")
        print("Alternative docs: http://localhost:8000/redoc")
        
        uvicorn.run(
            "fastapi_app:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
    else:
        print("Failed to load model. Exiting.")
