"""
Plant Disease CNN Detection API
CNN-based plant disease classification using PlantVillage dataset
"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional, Dict
from datetime import datetime
from pydantic import BaseModel

from app.database import get_db
from app.ml_models.plant_disease_cnn import (
    predict_plant_disease_cnn, 
    train_plant_disease_cnn, 
    download_plantvillage_dataset, 
    get_cnn_detector,
    get_mendeley_class_info,
    setup_mendeley_dataset
)

router = APIRouter()

class PlantDiseaseCNNResponse(BaseModel):
    success: bool
    model_info: Optional[Dict] = None
    plant_identification: Optional[Dict] = None
    disease_analysis: Optional[Dict] = None
    treatment_recommendations: Optional[Dict] = None
    prevention_guide: Optional[List[str]] = None
    timestamp: str

@router.post("/predict", response_model=PlantDiseaseCNNResponse)
async def predict_plant_disease_cnn_api(
    image: UploadFile = File(...),
    dataset_type: str = Form("plantvillage"),
    db: Session = Depends(get_db)
):
    """
    Predict plant disease using trained CNN model
    Automatically identifies plant type and disease
    Provides comprehensive treatment recommendations
    
    Parameters:
    - image: Leaf image file
    - dataset_type: "plantvillage" or "mendeley" (default: plantvillage)
    """
    try:
        # Validate dataset type
        if dataset_type not in ['plantvillage', 'mendeley']:
            raise HTTPException(status_code=400, detail="dataset_type must be 'plantvillage' or 'mendeley'")
        
        # Validate image file
        if not image.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Read image data
        image_data = await image.read()
        
        if len(image_data) > 10 * 1024 * 1024:  # 10MB limit
            raise HTTPException(status_code=400, detail="Image file too large (max 10MB)")
        
        # Predict disease using CNN
        result = predict_plant_disease_cnn(image_data, dataset_type)
        
        if not result.get('success'):
            raise HTTPException(status_code=500, detail=result.get('error', 'Prediction failed'))
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"CNN prediction error: {str(e)}")

@router.post("/train")
async def train_cnn_model(
    dataset_path: Optional[str] = Form(None),
    dataset_type: str = Form("plantvillage"),
    db: Session = Depends(get_db)
):
    """
    Train CNN model on specified dataset
    Parameters:
    - dataset_path: Path to dataset (optional, will download if not provided)
    - dataset_type: "plantvillage" or "mendeley" (default: plantvillage)
    """
    try:
        # Validate dataset type
        if dataset_type not in ['plantvillage', 'mendeley']:
            raise HTTPException(status_code=400, detail="dataset_type must be 'plantvillage' or 'mendeley'")
        
        # Start training
        success = train_plant_disease_cnn(dataset_path, dataset_type)
        
        if success:
            return {
                "success": True,
                "message": f"CNN model training completed successfully for {dataset_type} dataset",
                "dataset_type": dataset_type,
                "timestamp": datetime.now().isoformat()
            }
        else:
            return {
                "success": False,
                "message": f"CNN model training failed for {dataset_type} dataset",
                "dataset_type": dataset_type,
                "timestamp": datetime.now().isoformat()
            }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Training error: {str(e)}")

@router.post("/download-dataset")
async def download_dataset_api(db: Session = Depends(get_db)):
    """
    Download PlantVillage dataset from Kaggle
    Required for training the CNN model
    """
    try:
        success = download_plantvillage_dataset()
        
        if success:
            return {
                "success": True,
                "message": "PlantVillage dataset downloaded successfully",
                "timestamp": datetime.now().isoformat()
            }
        else:
            return {
                "success": False,
                "message": "Failed to download dataset. Install kagglehub: pip install kagglehub",
                "timestamp": datetime.now().isoformat()
            }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Dataset download error: {str(e)}")

@router.get("/model-info")
async def get_model_info_api(dataset_type: str = "plantvillage"):
    """Get information about the CNN model"""
    try:
        # Validate dataset type
        if dataset_type not in ['plantvillage', 'mendeley']:
            raise HTTPException(status_code=400, detail="dataset_type must be 'plantvillage' or 'mendeley'")
        
        detector = get_cnn_detector(dataset_type)
        
        model_info = {
            "name": "Plant Disease CNN",
            "type": "Convolutional Neural Network",
            "training_dataset": "PlantVillage" if dataset_type == "plantvillage" else "Mendeley (39 classes)",
            "num_classes": detector.num_classes,
            "input_size": detector.config['input_size'],
            "model_trained": detector.model_trained,
            "tensorflow_available": detector.tensorflow_available,
            "kaggle_available": detector.kaggle_available,
            "class_names": detector.class_names[:10],  # Show first 10 classes
            "total_classes": len(detector.class_names),
            "architecture": detector.config['architecture']
        }
        
        # Add Mendeley-specific info
        if dataset_type == "mendeley":
            model_info.update({
                "dataset_info": {
                    "source": "https://data.mendeley.com/datasets/tywbtsjrjv/1",
                    "total_images": 61486,
                    "augmentation_techniques": [
                        "Image flipping", "Gamma correction", "Noise injection", 
                        "PCA color augmentation", "Rotation", "Scaling"
                    ]
                }
            })
        
        return {
            "success": True,
            "dataset_type": dataset_type,
            "model_info": model_info,
            "config": detector.config,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting model info: {str(e)}")

@router.get("/mendeley-info")
async def get_mendeley_info():
    """Get Mendeley dataset specific information"""
    try:
        mendeley_info = get_mendeley_class_info()
        
        return {
            "success": True,
            "mendeley_dataset": {
                "source": "https://data.mendeley.com/datasets/tywbtsjrjv/1",
                "title": "Identification of Plant Leaf Diseases Using a 9-layer Deep Convolutional Neural Network",
                "total_images": 61486,
                "num_classes": mendeley_info['num_classes'],
                "input_size": mendeley_info['input_size'],
                "architecture": mendeley_info['architecture'],
                "augmentation_techniques": [
                    "Image flipping", "Gamma correction", "Noise injection", 
                    "PCA color augmentation", "Rotation", "Scaling"
                ],
                "class_names": mendeley_info['class_names']
            },
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting Mendeley info: {str(e)}")

@router.post("/setup-mendeley")
async def setup_mendeley_api(
    dataset_path: str = Form(...),
    db: Session = Depends(get_db)
):
    """
    Setup Mendeley dataset path
    Parameters:
    - dataset_path: Path to the Mendeley dataset directory
    """
    try:
        success = setup_mendeley_dataset(dataset_path)
        
        if success:
            return {
                "success": True,
                "message": f"Mendeley dataset path set to: {dataset_path}",
                "dataset_path": dataset_path,
                "timestamp": datetime.now().isoformat()
            }
        else:
            return {
                "success": False,
                "message": f"Dataset path does not exist: {dataset_path}",
                "timestamp": datetime.now().isoformat()
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error setting up Mendeley dataset: {str(e)}")

@router.get("/health-check")
async def health_check_api():
    """Check the health of the CNN disease detection system"""
    try:
        plantvillage_detector = get_cnn_detector('plantvillage')
        mendeley_detector = get_cnn_detector('mendeley')
        
        plantvillage_status = "healthy" if plantvillage_detector.model_trained else "needs_training"
        mendeley_status = "healthy" if mendeley_detector.model_trained else "needs_training"
        
        return {
            "success": True,
            "system_status": {
                "plantvillage": {
                    "status": plantvillage_status,
                    "num_classes": plantvillage_detector.num_classes,
                    "model_trained": plantvillage_detector.model_trained
                },
                "mendeley": {
                    "status": mendeley_status,
                    "num_classes": mendeley_detector.num_classes,
                    "model_trained": mendeley_detector.model_trained,
                    "architecture": mendeley_detector.config['architecture']
                }
            },
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return {
            "success": False,
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

@router.get("/supported-plants")
async def get_supported_plants_api():
    """Get list of supported plants for CNN disease detection"""
    try:
        detector = get_cnn_detector()
        
        # Extract unique plants from class names
        plants = set()
        for class_name in detector.class_names:
            if '___' in class_name:
                plant = class_name.split('___')[0].replace('_', ' ').title()
                plants.add(plant)
        
        supported_plants = sorted(list(plants))
        
        return {
            "success": True,
            "supported_plants": supported_plants,
            "total_plants": len(supported_plants),
            "total_disease_classes": len(detector.class_names),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting supported plants: {str(e)}")
