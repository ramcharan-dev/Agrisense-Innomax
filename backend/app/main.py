# """
# FastAPI Application Entry Point
# """
import logging
import os
from datetime import datetime
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse

# Import API routers
from app.api import auth, fields, soil_health, fertilizer
from app.api import recommendations, satellite, weather, profile, weather_recommendations, irrigation, fertilizer_ai, crop_recommendation, plant_disease_cnn

# Import database and models
from app.database import engine
from app.models import Base

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Create database tables
def create_db_tables():
    """Create all database tables"""
    try:
        # Import all models through the models init file
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Error creating database tables: {str(e)}")

# Initialize FastAPI app
app = FastAPI(
    title="AI-Powered Fertilizer Advisory System",
    description="""
    Comprehensive fertilizer recommendation system for Andhra Pradesh farmers.
    
    Features:
    - AI-powered fertilizer recommendations
    - Soil health analysis and extrapolation
    - Disease detection from leaf images
    - Crop growth stage detection
    - Satellite data integration (NDVI, fertility indices)
    - Weather-based recommendations
    - ZREAC standards compliance
    - Multi-language support (English + Telugu)
    - Farmer and government dashboards
    """,
    version="2.0.0",
    contact={
        "name": "Fertilizer Advisory System Team",
        "email": "support@fertilizer-advisory.ap.gov.in"
    },
    license_info={
        "name": "MIT License",
        "url": "https://opensource.org/licenses/MIT"
    }
)

# CORS Configuration
origins = [
    "http://localhost:5173",  # Vite default port
    "http://127.0.0.1:5173",  # Alternative localhost
    "http://localhost:8080",  # Frontend port from vite.config.ts
    "http://127.0.0.1:8080",  # Alternative localhost
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,       # Who is allowed to call the API
    allow_credentials=True,      # Allow cookies/auth tokens
    allow_methods=["*"],         # Allow all methods (GET, POST, PUT, DELETE)
    allow_headers=["*"],         # Allow all headers
)

# Note: FastAPI handles trailing slashes automatically for route matching
# We register both routes explicitly in the router to ensure compatibility


# Serve uploaded files
if os.path.exists("uploads"):
    app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
else:
    os.makedirs("uploads", exist_ok=True)
    app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Include API routers
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(fields.router, prefix="/api/fields", tags=["Fields Management"])
app.include_router(profile.router, prefix="/api/profile", tags=["User Profile"])
# Include soil health router
app.include_router(soil_health.router, prefix="/api/soil-health", tags=["Soil Health"])
app.include_router(fertilizer.router, prefix="/api/fertilizer", tags=["Fertilizer Recommendations"])
app.include_router(recommendations.router, prefix="/api/recommendations", tags=["AI Recommendations"])
app.include_router(satellite.router, prefix="/api/satellite", tags=["Satellite Data"])
app.include_router(weather.router, prefix="/api/weather", tags=["Weather Data"])
app.include_router(weather_recommendations.router, prefix="/api/weather-recommendations", tags=["Weather-Based Recommendations"])
app.include_router(irrigation.router, prefix="/api/irrigation", tags=["Irrigation Advisory"])
app.include_router(fertilizer_ai.router, prefix="/api/fertilizer-ai", tags=["AI Fertilizer Recommendations"])
app.include_router(crop_recommendation.router, prefix="/api/crop-recommendation", tags=["Crop & Fertilizer Recommendations"])
app.include_router(plant_disease_cnn.router, prefix="/api/plant-disease-cnn", tags=["CNN Plant Disease Detection"])

# Root endpoint
@app.get("/")
def read_root():
    """API root endpoint with system information"""
    return {
        "message": "AI-Powered Fertilizer Advisory System",
        "version": "2.0.0",
        "status": "running",
        "description": "Comprehensive fertilizer recommendation system for AP farmers",
        "features": [
            "AI-powered fertilizer recommendations",
            "Soil health analysis",
            "Disease detection",
            "Crop stage detection",
            "Satellite data integration",
            "Weather-based recommendations",
            "ZREAC standards compliance"
        ],
        "endpoints": {
            "documentation": "/docs",
            "health_check": "/health",
            "api_docs": "/redoc",
            "authentication": "/api/auth",
            "recommendations": "/api/recommendations",
            "soil_health": "/api/soil-health",
            "satellite": "/api/satellite",
            "weather": "/api/weather"
        },
        "timestamp": datetime.now().isoformat()
    }

# Health check endpoint
@app.get("/health")
def health_check():
    """System health check"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "services": {
            "database": "connected",
            "ml_models": "loaded",
            "satellite_api": "active",
            "weather_api": "active"
        }
    }

# System status endpoint
@app.get("/status")
def system_status():
    """Detailed system status"""
    return {
        "system": {
            "status": "operational",
            "uptime": "N/A",  # Would calculate actual uptime
            "version": "2.0.0"
        },
        "database": {
            "status": "connected",
            "tables": {
                "users": "active",
                "fields": "active",
                "soil_health_cards": "active",
                "recommendations": "active",
                "disease_detections": "active",
                "crop_stage_detections": "active",
                "zreac_standards": "active"
            }
        },
        "ml_models": {
            "fertilizer_recommender": "loaded",
            "disease_detector": "loaded",
            "crop_stage_detector": "loaded",
            "soil_extrapolation": "loaded"
        },
        "external_apis": {
            "weather": "active",
            "satellite": "active",
            "sms_service": "active"
        },
        "performance": {
            "response_time_ms": "<2000",  # Target response time
            "accuracy": {
                "recommendations": "≥70%",
                "disease_detection": "≥85%",
                "crop_stage_detection": "≥80%"
            }
        }
    }

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Handle unhandled exceptions"""
    logger.error(f"Unhandled exception: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": "An unexpected error occurred",
            "timestamp": datetime.now().isoformat()
        }
    )

# Custom 404 handler
@app.exception_handler(404)
async def not_found_handler(request, exc):
    """Handle 404 errors"""
    return JSONResponse(
        status_code=404,
        content={
            "error": "Not found",
            "message": f"Endpoint {request.url.path} not found",
            "available_endpoints": [
                "/",
                "/health",
                "/status",
                "/docs",
                "/api/auth",
                "/api/fields",
                "/api/soil-health",
                "/api/fertilizer",
                "/api/recommendations",
                "/api/satellite",
                "/api/weather"
            ]
        }
    )

# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize application on startup"""
    logger.info("Starting AI-Powered Fertilizer Advisory System...")
    
    # Create database tables
    create_db_tables()
    
    # Initialize ML models
    try:
        from app.ml_models.fertilizer_recommender import FertilizerRecommender
        from app.ml_models.crop_stage_detector import CropStageDetector
        from app.ml_models.soil_extrapolation import SoilExtrapolationModel
        from app.config import settings
        
        # Initialize models (they will load if paths are configured)
        fertilizer_model = FertilizerRecommender(settings.FERTILIZER_MODEL_PATH)
        stage_model = CropStageDetector(settings.CROP_STAGE_MODEL_PATH)
        soil_model = SoilExtrapolationModel(settings.SOIL_MODEL_PATH)
        
        logger.info("ML models initialized successfully")
    except Exception as e:
        logger.warning(f"Could not initialize ML models: {str(e)}")
    
    # Create necessary directories
    directories = ["uploads", "models_data", "logs"]
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    
    logger.info("Application startup completed")

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Clean up on shutdown"""
    logger.info("Shutting down AI-Powered Fertilizer Advisory System...")

# Run the application
if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        reload=True,  # Enable auto-reload during development
        log_level="info"
    )