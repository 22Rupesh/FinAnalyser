from fastapi import APIRouter, UploadFile, File, HTTPException
from app.chain import AnalysisPipeline
from app.config import MAX_FILE_SIZE
from app.models import AnalysisResponse

router = APIRouter()
pipeline = AnalysisPipeline()

@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_document(file: UploadFile = File(...)):
    if file.size and file.size > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File too large. Maximum size is 50MB.")
    
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
    
    contents = await file.read()
    
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File too large. Maximum size is 50MB.")
    
    result = await pipeline.process(contents)
    return result

@router.get("/health")
async def health_check():
    return {"status": "healthy"}