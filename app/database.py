from pymongo import MongoClient
from datetime import datetime
from typing import List, Optional
from bson import ObjectId
from .models import OCRResult


class Database:
    def __init__(self, connection_string: str = "mongodb://localhost:27017/", db_name: str = "ocr_database"):
        self.client = MongoClient(connection_string)
        self.db = self.client[db_name]
        self.collection = self.db["ocr_results"]
        
        # Create indexes for better query performance
        self.collection.create_index("filename")
        self.collection.create_index("created_at")

    def save_ocr_result(self, result: OCRResult) -> str:
        """Save OCR result to MongoDB and return the document ID"""
        document = {
            "filename": result.filename,
            "extracted_text": result.extracted_text,
            "created_at": datetime.utcnow()
        }
        
        result_id = self.collection.insert_one(document).inserted_id
        return str(result_id)

    def get_all_results(self) -> List[OCRResult]:
        """Retrieve all OCR results, sorted by creation date (newest first)"""
        documents = self.collection.find().sort("created_at", -1)
        
        results = []
        for doc in documents:
            results.append(
                OCRResult(
                    id=str(doc["_id"]),
                    filename=doc["filename"],
                    extracted_text=doc["extracted_text"],
                    created_at=doc["created_at"]
                )
            )
        
        return results

    def get_result_by_id(self, result_id: str) -> Optional[OCRResult]:
        """Get a specific OCR result by MongoDB ObjectId"""
        try:
            doc = self.collection.find_one({"_id": ObjectId(result_id)})
            
            if doc:
                return OCRResult(
                    id=str(doc["_id"]),
                    filename=doc["filename"],
                    extracted_text=doc["extracted_text"],
                    created_at=doc["created_at"]
                )
        except Exception:
            pass
        
        return None

    def get_results_by_filename(self, filename: str) -> List[OCRResult]:
        """Get all results for a specific filename"""
        documents = self.collection.find({"filename": filename}).sort("created_at", 1)
        
        results = []
        for doc in documents:
            results.append(
                OCRResult(
                    id=str(doc["_id"]),
                    filename=doc["filename"],
                    extracted_text=doc["extracted_text"],
                    created_at=doc["created_at"]
                )
            )
        
        return results

    def delete_result_by_id(self, result_id: str) -> bool:
        """Delete a specific result by ID"""
        try:
            result = self.collection.delete_one({"_id": ObjectId(result_id)})
            return result.deleted_count > 0
        except Exception:
            return False

    def delete_all_results(self) -> int:
        """Delete all OCR results and return count of deleted documents"""
        result = self.collection.delete_many({})
        return result.deleted_count

    def get_statistics(self) -> dict:
        """Get statistics about stored results"""
        total_count = self.collection.count_documents({})
        
        pipeline = [
            {
                "$group": {
                    "_id": "$filename",
                    "count": {"$sum": 1}
                }
            },
            {
                "$sort": {"count": -1}
            }
        ]
        
        files_processed = list(self.collection.aggregate(pipeline))
        
        return {
            "total_results": total_count,
            "unique_files": len(files_processed),
            "files_processed": files_processed
        }

    def close(self):
        """Close MongoDB connection"""
        self.client.close()