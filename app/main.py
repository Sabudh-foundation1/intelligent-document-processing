from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os
from . import routers
from .services import ImageProcessingService, OCRService
from .database import Database


# Load environment variables
load_dotenv()

# Get configuration from environment
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
MONGODB_URI = os.getenv("MONGODB_URI")
MONGODB_DB_NAME = os.getenv("MONGODB_DB_NAME", "ocr_database")
LOCAL_FILES_PATH = os.getenv("LOCAL_FILES_PATH", "./IDP Dataset")  # Path to your local files

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found in environment variables")

# Initialize database
db = Database(connection_string=MONGODB_URI, db_name=MONGODB_DB_NAME)

# Initialize services
image_service = ImageProcessingService()
ocr_service = OCRService(api_key=GEMINI_API_KEY, db=db)

# Set global instances in routers
routers.image_service = image_service
routers.ocr_service = ocr_service
routers.LOCAL_FILES_PATH = LOCAL_FILES_PATH

# Create FastAPI app
app = FastAPI(
    title="OCR API",
    description="API for OCR processing of images and PDFs using Google Gemini",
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

# Include routers
app.include_router(routers.router, prefix="/api/v1", tags=["OCR"])


@app.get("/")
async def root():
    return {
        "message": "OCR API is running",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    try:
        # Test MongoDB connection
        db.collection.find_one()
        db_status = "connected"
    except Exception as e:
        db_status = f"error: {str(e)}"
    
    return {
        "status": "healthy",
        "database": db_status,
        "services": "initialized"
    }


@app.on_event("shutdown")
async def shutdown_event():
    """Close database connection on shutdown"""
    db.close()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)