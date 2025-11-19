from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ImageUploadResponse(BaseModel):
    message: str
    total_files: int
    processed_files: int


class OCRResult(BaseModel):
    id: Optional[str] = None  # MongoDB ObjectId as string
    filename: str
    extracted_text: str
    created_at: Optional[datetime] = None


class OCRProcessRequest(BaseModel):
    num_images: int = 5


class OCRProcessResponse(BaseModel):
    message: str
    total_processed: int
    results: list[OCRResult]