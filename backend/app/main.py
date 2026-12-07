
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.app.services.text_analyzer import analyze_offer_text
from backend.app.services.url_analyzer import analyze_url
from backend.app.services.document_analyzer import analyze_document


MAX_FILE_SIZE = 8 * 1024 * 1024

app = FastAPI(
    title="INTRUST API",
    description="AI-Powered Internship Offer Risk Analysis",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TextAnalysisRequest(BaseModel):
    text: str = Field(min_length=30, max_length=10000)
    claimed_company: str | None = None
    source_type: str | None = "internship_offer"


class URLAnalysisRequest(BaseModel):
    url: str
    claimed_company: str | None = None


@app.get("/")
def home():
    return {
        "project": "INTRUST",
        "message": "Welcome to INTRUST API!",
        "status": "running"
    }


@app.get("/api/v1/health")
def health_check():
    return {
        "status": "ok",
        "version": "1.0.0",
        "project": "INTRUST"
    }


@app.post("/api/v1/analyze/text")
def analyze_text(request: TextAnalysisRequest):
    try:
        return analyze_offer_text(
            text=request.text,
            claimed_company=request.claimed_company
        )
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@app.post("/api/v1/analyze/url")
def analyze_url_endpoint(request: URLAnalysisRequest):
    return analyze_url(
        url=request.url,
        claimed_company=request.claimed_company
    )


@app.post("/api/v1/analyze/document")
async def analyze_document_endpoint(
    file: UploadFile = File(...),
    claimed_company: str | None = Form(None)
):
    try:
        filename = file.filename or "uploaded_document"

        # Read at most 8 MB + 1 byte to enforce the limit.
        file_bytes = await file.read(MAX_FILE_SIZE + 1)

        if not file_bytes:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty."
            )

        if len(file_bytes) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="File size exceeds the 8 MB limit."
            )

        return analyze_document(
            file_bytes=file_bytes,
            filename=filename,
            claimed_company=claimed_company
        )

    finally:
        await file.close()
