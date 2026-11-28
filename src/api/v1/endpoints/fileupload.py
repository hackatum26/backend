from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from uuid import UUID
from pydantic import BaseModel
import boto3
import os

router = APIRouter()

ALLOWED_TYPES = {"application/pdf"}

# Mock database of valid lecture IDs (replace with your actual DB lookup)
VALID_LECTURES = {
    "Grundlagen: Datenbanken",
    "i2dl",
    "ml",
    "nlp",
    "aim",
}

S3_BUCKET_URL = os.environ.get("S3_ENDPOINT", "http://localhost:3900")


# Pydantic models matching the OpenAPI components/schemas
class UploadResponse(BaseModel):
    lecture_id: str
    filename: str
    content_type: str = "application/pdf"
    status: str


class ErrorResponse(BaseModel):
    detail: str


@router.post(
    "/documents/upload",
    operation_id="uploadLecturePdfDocument",
    tags=["Documents"],
    response_model=UploadResponse,
    responses={
        400: {
            "model": ErrorResponse,
            "description": "Invalid file type (non-PDF) or malformed request",
        },
        404: {"model": ErrorResponse, "description": "Lecture not found"},
    },
)
async def upload_lecture_pdf_document(
    lecture_id: str = Form(...),
    category: str = Form(...),
    file: UploadFile = File(...),
):
    # 1. Verify the lecture exists (404)
    if lecture_id not in VALID_LECTURES:
        raise HTTPException(
            status_code=404,
            detail="Lecture with the provided ID does not exist.",
        )

    # 2. Validate MIME type strictly for PDF (400)
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed.",
        )

    # 3. Verify PDF magic bytes (%PDF-) to prevent renamed non-PDF files
    header = await file.read(5)
    await file.seek(0)
    if header != b"%PDF-":
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file content.",
        )

    try:
        s3_client = boto3.client(
            "s3",
            endpoint_url=S3_BUCKET_URL,
            region_name="garage",
            aws_access_key_id="GK1d9288bc9a26cf100b688cc0",
            aws_secret_access_key="50ee10a1b0184aa959c11cca9263d7c26d0a939d5437246a6b75bc6f32406b70",
        )
        s3_client.upload_fileobj(
            file.file, "queue", f"{lecture_id}/{category}/{file.filename}"
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"S3 upload failed: {e}")

    return UploadResponse(
        lecture_id=lecture_id,
        filename=file.filename,
        content_type="application/pdf",
        status="uploaded",
    )
