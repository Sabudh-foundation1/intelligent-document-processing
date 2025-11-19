<<<<<<< HEAD
# OCR API Project

A FastAPI-based OCR (Optical Character Recognition) system that processes images and PDFs using Google Gemini AI with MongoDB storage.

## Project Structure

```
flat-project/
├── app/
│   ├── services.py      # Image processing and OCR services
│   ├── database.py      # Database operations
│   ├── models.py        # Pydantic models
│   ├── routers.py       # API endpoints
│   └── main.py          # FastAPI application
├── requirements.txt     # Python dependencies
├── .env                 # Environment variables
└── .gitignore          # Git ignore rules
```

## Features

- **Automatic local file loading** from IDP Dataset directory
- Upload images (PNG, JPG, JPEG, BMP, GIF) and PDF files (optional)
- Extract text using Google Gemini AI OCR
- Store results in MongoDB with indexing
- Export results to CSV
- Query by filename or ID
- Database statistics and analytics
- RESTful API with comprehensive endpoints

## Installation

1. **Clone the repository**
```bash
git clone <your-repo-url>
cd flat-project
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Install system dependencies for PDF processing**

For Ubuntu/Debian:
```bash
sudo apt-get install poppler-utils
```

For macOS:
```bash
brew install poppler
```

For Windows:
- Download poppler from: https://github.com/oschwartz10612/poppler-windows/releases/
- Add to PATH

5. **Install and start MongoDB**

For Ubuntu/Debian:
```bash
sudo apt-get install mongodb
sudo systemctl start mongodb
```

For macOS:
```bash
brew tap mongodb/brew
brew install mongodb-community
brew services start mongodb-community
```

For Windows:
- Download MongoDB from: https://www.mongodb.com/try/download/community
- Install and start MongoDB service

Or use MongoDB Atlas (cloud):
- Sign up at https://www.mongodb.com/cloud/atlas
- Create a cluster and get connection string
- Update MONGODB_URI in .env

6. **Configure environment variables**
```bash
cp .env.example .env
# Edit .env and add:
# - Your GEMINI_API_KEY
# - Your MONGODB_URI (if using Atlas or custom setup)
# - Your LOCAL_FILES_PATH (path to your IDP Dataset folder)
```

7. **Organize your files**
```bash
# Your project structure should look like:
flat-project/
├── app/
├── IDP Dataset/          # Put your images/PDFs here
│   ├── invoice1.pdf
│   ├── document.jpg
│   └── ...
├── requirements.txt
└── .env
```

## Usage

### Start the server

```bash
# From project root
uvicorn app.main:app --reload

# Or
python -m app.main
```

The API will be available at `http://localhost:8000`

### API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### API Endpoints

#### Load Local Files (Automatic)
```bash
POST /api/v1/load-local-files
# Automatically loads all images/PDFs from your IDP Dataset folder
```

#### List Local Files
```bash
GET /api/v1/list-local-files
# See all available files in your local directory
```

#### Upload Files (Manual - Optional)
```bash
POST /api/v1/upload
# Manually upload files via HTTP (alternative method)
```

#### Process OCR
```bash
POST /api/v1/process
# Body: {"num_images": 5}
# Process loaded images with OCR
```

#### Get All Results
```bash
GET /api/v1/results
# Retrieve all OCR results from database
```

#### Get Specific Result
```bash
GET /api/v1/results/{result_id}
# Get a specific OCR result by MongoDB ObjectId
```

#### Get Results by Filename
```bash
GET /api/v1/results/filename/{filename}
# Get all results for a specific filename
```

#### Get Statistics
```bash
GET /api/v1/statistics
# Get database statistics (total results, unique files, etc.)
```

#### Export to CSV
```bash
GET /api/v1/export/csv
# Download all results as CSV file
```

#### Clear Results
```bash
DELETE /api/v1/results
# Clear all OCR results from database
```

#### Delete Specific Result
```bash
DELETE /api/v1/results/{result_id}
# Delete a specific result by MongoDB ObjectId
```

#### Clear Loaded Images
```bash
DELETE /api/v1/images
# Clear loaded images from memory
```

#### Check Status
```bash
GET /api/v1/status
# Get current system status
```

## Example Usage with Python

```python
import requests

# List files in your local directory
response = requests.get('http://localhost:8000/api/v1/list-local-files')
print(response.json())

# Load files from local directory automatically
response = requests.post('http://localhost:8000/api/v1/load-local-files')
print(response.json())
# Output: {"message": "Successfully loaded 15 out of 15 files...", ...}

# Process OCR on loaded files
response = requests.post('http://localhost:8000/api/v1/process', json={"num_images": 5})
print(response.json())

# Get all results
response = requests.get('http://localhost:8000/api/v1/results')
print(response.json())

# Export to CSV
response = requests.get('http://localhost:8000/api/v1/export/csv')
with open('results.csv', 'wb') as f:
    f.write(response.content)
```

## Example Usage with cURL

```bash
# List local files
curl -X GET "http://localhost:8000/api/v1/list-local-files"

# Load files from local directory
curl -X POST "http://localhost:8000/api/v1/load-local-files"

# Process OCR
curl -X POST "http://localhost:8000/api/v1/process" \
  -H "Content-Type: application/json" \
  -d '{"num_images": 5}'

# Get all results
curl -X GET "http://localhost:8000/api/v1/results"

# Export to CSV
curl -X GET "http://localhost:8000/api/v1/export/csv" -o results.csv

# Get statistics
curl -X GET "http://localhost:8000/api/v1/statistics"

# Get results by filename
curl -X GET "http://localhost:8000/api/v1/results/filename/image1.jpg"
```

## Environment Variables

- `GEMINI_API_KEY`: Your Google Gemini API key (required)
- `MONGODB_URI`: MongoDB connection string (default: mongodb://localhost:27017/)
- `MONGODB_DB_NAME`: MongoDB database name (default: ocr_database)
- `LOCAL_FILES_PATH`: Path to your local files directory (default: ./IDP Dataset)
- `HOST`: Server host (default: 0.0.0.0)
- `PORT`: Server port (default: 8000)

## Database Schema

MongoDB stores OCR results in the `ocr_results` collection with the following simplified structure:

```javascript
{
  "_id": ObjectId("507f1f77bcf86cd799439011"),  // Auto-generated MongoDB ID
  "filename": "image1.jpg",                      // Original filename
  "extracted_text": "Extracted text content...", // OCR extracted text
  "created_at": ISODate("2024-01-15T10:30:00Z") // Timestamp
}
```

### Indexes
- `filename`: For quick filename lookups
- `created_at`: For time-based sorting

### What Gets Stored
- **ID**: Automatically generated MongoDB ObjectId
- **Filename**: Original name of the uploaded image/PDF
- **Extracted Text**: OCR results from Google Gemini AI
- **Created At**: Timestamp when the OCR was processed

## Workflow

### Basic Workflow (Local Files)

1. **Place your files** in the `IDP Dataset` folder (or path specified in `.env`)
2. **Start the server**: `uvicorn app.main:app --reload`
3. **Load files automatically**: 
   ```bash
   curl -X POST "http://localhost:8000/api/v1/load-local-files"
   ```
4. **Process OCR**:
   ```bash
   curl -X POST "http://localhost:8000/api/v1/process" -H "Content-Type: application/json" -d '{"num_images": 10}'
   ```
5. **View results**: Visit `http://localhost:8000/api/v1/results` or export to CSV

### Alternative Workflow (Manual Upload)

If you prefer to upload files via HTTP instead of using local directory:
1. Use the `/api/v1/upload` endpoint with multipart form data
2. Then proceed with `/api/v1/process` as usual

## Notes

- **Local files are automatically discovered** from your `IDP Dataset` directory
- Images are kept in memory until explicitly cleared or server restart
- All OCR results are persisted in MongoDB with automatic indexing
- MongoDB ObjectIds are used as document identifiers
- The system uses Google Gemini 2.5 Flash model for OCR
- Database statistics provide insights into processing history
- Supports nested folders - system will search recursively for supported files

## MongoDB Connection Options

### Local MongoDB
```bash
MONGODB_URI=mongodb://localhost:27017/
MONGODB_DB_NAME=ocr_database
```

### MongoDB Atlas (Cloud)
```bash
MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/?retryWrites=true&w=majority
MONGODB_DB_NAME=ocr_database
```

### MongoDB with Authentication
```bash
MONGODB_URI=mongodb://username:password@localhost:27017/
MONGODB_DB_NAME=ocr_database
```

## License

MIT License
=======
# intelligent-document-processing
>>>>>>> 498987b5c6c6e60a45bfb36c14cb06f8b511ca6a
