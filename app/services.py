from PIL import Image
from pdf2image import convert_from_path
import google.generativeai as genai
import os
from typing import List, Tuple
from .models import OCRResult
from .database import Database


class ImageProcessingService:
    def __init__(self):
        self.all_opened_images: List[Image.Image] = []

    def load_files(self, file_paths: List[str]) -> Tuple[int, int]:
        """Load images and PDFs, return (total_files, processed_files)"""
        total_files = len(file_paths)
        processed_files = 0

        print(f"Processing {total_files} files...")

        for file_path in file_paths:
            file_name = os.path.basename(file_path)

            try:
                # Check if it's a regular image
                if file_path.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif')):
                    img = Image.open(file_path)
                    self.all_opened_images.append(img)
                    print(f"  [Image] Loaded: {file_name} (Size: {img.size})")
                    processed_files += 1

                # Check if it's a PDF
                elif file_path.lower().endswith('.pdf'):
                    pdf_pages_as_images = convert_from_path(file_path)
                    self.all_opened_images.extend(pdf_pages_as_images)
                    print(f"  [PDF]   Loaded: {file_name} ({len(pdf_pages_as_images)} pages)")
                    processed_files += 1

                else:
                    print(f"  [Skip]  Skipping unsupported file: {file_name}")

            except Exception as e:
                print(f"  [Error] Failed to process {file_name}: {e}")

        return total_files, processed_files

    def get_loaded_images(self) -> List[Image.Image]:
        return self.all_opened_images

    def clear_images(self):
        self.all_opened_images = []


class OCRService:
    def __init__(self, api_key: str, db: Database):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel("gemini-2.5-flash")
        self.db = db
        self.ocr_prompt = """
You are a high-precision Optical Character Recognition (OCR) system.
Transcribe all text from the image exactly as it appears.
Preserve original line breaks and spacing.
Exclude any scanner-related labels or visual marks such as "Scanned by CamScanner" or red check marks that may indicate signatures.
Do not include commentary or explanations.
"""

    def process_images(self, images: List[Image.Image], num_images: int = 5) -> List[OCRResult]:
        """Process images with OCR and save to database"""
        extraction_results = []
        images_to_process = images[:num_images]
        total_images = len(images_to_process)

        print(f"--- Starting extraction for {total_images} images/pages... ---\n")

        for i, img in enumerate(images_to_process):
            # Get the original filename
            filename = img.filename if hasattr(img, 'filename') and img.filename else f"unknown_image_{i}"
            # Extract just the basename (remove path if present)
            filename = os.path.basename(filename)

            print(f"  [{i+1}/{total_images}] Processing: {filename}")
            print(f"               Size: {img.width}x{img.height} pixels")

            try:
                response = self.model.generate_content([self.ocr_prompt, img])
                
                result = OCRResult(
                    filename=filename,
                    extracted_text=response.text
                )
                
                # Save to database
                result_id = self.db.save_ocr_result(result)
                result.id = result_id
                
                extraction_results.append(result)
                print(f" Success! Saved with ID: {result_id}\n")

            except Exception as e:
                print(f" Error: {e}\n")
                result = OCRResult(
                    filename=filename,
                    extracted_text=f"ERROR: {e}"
                )
                
                result_id = self.db.save_ocr_result(result)
                result.id = result_id
                
                extraction_results.append(result)

        print("--- ✅ All processing complete! ---\n")
        return extraction_results

    def export_to_csv(self, output_file: str = "all_extracted_text.csv"):
        """Export all results from database to CSV"""
        import pandas as pd
        
        results = self.db.get_all_results()
        
        if results:
            data = [
                {
                    'id': r.id,
                    'filename': r.filename,
                    'extracted_text': r.extracted_text,
                    'created_at': r.created_at
                }
                for r in results
            ]
            
            df = pd.DataFrame(data)
            df.to_csv(output_file, index=False, encoding='utf-8')
            print(f"Successfully saved all extracted text to '{output_file}'")
            return output_file
        
        return None