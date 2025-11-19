from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from fastapi.responses import FileResponse
from typing import List
import os
import shutil
from .models import (
    ImageUploadResponse,
    OCRProcessRequest,
    OCRProcessResponse,
    OCRResult
)
from .services import ImageProcessingService, OCRService
from .database import Database


router = APIRouter()

# Global instances (will be initialized in main.py)
image_service: ImageProcessingService = None
ocr_service: OCRService = None
LOCAL_FILES_PATH: str = None


@router.post("/load-local-files", response_model=ImageUploadResponse)
async def load_local_files():
    """Load all images and PDFs from the local directory automatically"""
    if not LOCAL_FILES_PATH or not os.path.exists(LOCAL_FILES_PATH):
        raise HTTPException(
            status_code=400, 
            detail=f"Local files path not found or doesn't exist: {LOCAL_FILES_PATH}"
        )
    
    # Get all supported files from the directory
    supported_extensions = ('.png', '.jpg', '.jpeg', '.bmp', '.gif', '.pdf')
    file_paths = []
    
    for root, dirs, files in os.walk(LOCAL_FILES_PATH):
        for file in files:
            if file.lower().endswith(supported_extensions):
                file_paths.append(os.path.join(root, file))
    
    if not file_paths:
        raise HTTPException(
            status_code=404,
            detail=f"No supported files found in {LOCAL_FILES_PATH}"
        )
    
    # Load files into image service
    total_files, processed_files = image_service.load_files(file_paths)
    
    return ImageUploadResponse(
        message=f"Successfully loaded {processed_files} out of {total_files} files from local directory",
        total_files=total_files,
        processed_files=processed_files
    )


@router.get("/list-local-files")
async def list_local_files():
    """List all available files in the local directory"""
    if not LOCAL_FILES_PATH or not os.path.exists(LOCAL_FILES_PATH):
        raise HTTPException(
            status_code=400,
            detail=f"Local files path not found: {LOCAL_FILES_PATH}"
        )
    
    supported_extensions = ('.png', '.jpg', '.jpeg', '.bmp', '.gif', '.pdf')
    files = []
    
    for root, dirs, filenames in os.walk(LOCAL_FILES_PATH):
        for filename in filenames:
            if filename.lower().endswith(supported_extensions):
                full_path = os.path.join(root, filename)
                rel_path = os.path.relpath(full_path, LOCAL_FILES_PATH)
                files.append({
                    "filename": filename,
                    "path": rel_path,
                    "size": os.path.getsize(full_path),
                    "extension": os.path.splitext(filename)[1]
                })
    
    return {
        "local_path": LOCAL_FILES_PATH,
        "total_files": len(files),
        "files": files
    }


@router.post("/upload", response_model=ImageUploadResponse)
async def upload_files(files: List[UploadFile] = File(...)):
    """Upload images or PDFs for OCR processing (alternative to local loading)"""
    if not files:
        raise HTTPException(status_code=400, detail="No files provided")
    
    # Create temp directory if it doesn't exist
    temp_dir = "temp_uploads"
    os.makedirs(temp_dir, exist_ok=True)
    
    file_paths = []
    
    # Save uploaded files temporarily
    for file in files:
        file_path = os.path.join(temp_dir, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        file_paths.append(file_path)
    
    # Load files into image service
    total_files, processed_files = image_service.load_files(file_paths)
    
    # Clean up temp files
    for file_path in file_paths:
        try:
            os.remove(file_path)
        except:
            pass
    
    return ImageUploadResponse(
        message=f"Successfully loaded {processed_files} out of {total_files} files",
        total_files=total_files,
        processed_files=processed_files
    )


@router.post("/process", response_model=OCRProcessResponse)
async def process_ocr(request: OCRProcessRequest):
    """Process loaded images with OCR"""
    images = image_service.get_loaded_images()
    
    if not images:
        raise HTTPException(status_code=400, detail="No images loaded. Please upload files first.")
    
    if request.num_images <= 0:
        raise HTTPException(status_code=400, detail="num_images must be greater than 0")
    
    results = ocr_service.process_images(images, request.num_images)
    
    return OCRProcessResponse(
        message=f"Successfully processed {len(results)} images",
        total_processed=len(results),
        results=results
    )


@router.get("/results", response_model=List[OCRResult])
async def get_all_results():
    """Get all OCR results from database"""
    results = ocr_service.db.get_all_results()
    return results


@router.get("/results/{result_id}", response_model=OCRResult)
async def get_result_by_id(result_id: str):
    """Get a specific OCR result by MongoDB ObjectId"""
    result = ocr_service.db.get_result_by_id(result_id)
    
    if not result:
        raise HTTPException(status_code=404, detail=f"Result with id {result_id} not found")
    
    return result


@router.get("/export/csv")
async def export_results_to_csv():
    """Export all results to CSV and download"""
    output_file = "all_extracted_text.csv"
    
    result_file = ocr_service.export_to_csv(output_file)
    
    if not result_file or not os.path.exists(result_file):
        raise HTTPException(status_code=404, detail="No results to export")
    
    return FileResponse(
        path=result_file,
        filename=output_file,
        media_type='text/csv'
    )


@router.delete("/results")
async def clear_all_results():
    """Clear all OCR results from database"""
    deleted_count = ocr_service.db.delete_all_results()
    return {
        "message": "All results cleared successfully",
        "deleted_count": deleted_count
    }


@router.delete("/images")
async def clear_loaded_images():
    """Clear all loaded images from memory"""
    image_service.clear_images()
    return {"message": "All loaded images cleared successfully"}


@router.get("/statistics")
async def get_statistics():
    """Get database statistics"""
    stats = ocr_service.db.get_statistics()
    return stats


@router.get("/results/filename/{filename}", response_model=List[OCRResult])
async def get_results_by_filename(filename: str):
    """Get all OCR results for a specific filename"""
    results = ocr_service.db.get_results_by_filename(filename)
    return results


@router.delete("/results/{result_id}")
async def delete_result(result_id: str):
    """Delete a specific OCR result by ID"""
    deleted = ocr_service.db.delete_result_by_id(result_id)
    
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Result with id {result_id} not found")
    
    return {"message": "Result deleted successfully", "id": result_id}


@router.get("/status")
async def get_status():
    """Get current system status"""
    loaded_images = len(image_service.get_loaded_images())
    stats = ocr_service.db.get_statistics()
    
    return {
        "loaded_images": loaded_images,
        "total_results_in_db": stats["total_results"],
        "unique_files_processed": stats["unique_files"],
        "status": "ready"
    }