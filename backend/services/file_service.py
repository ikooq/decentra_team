import os
import uuid
from pathlib import Path
from typing import Optional, Tuple
from fastapi import UploadFile, HTTPException
from ..core.config import settings


class FileService:
    def __init__(self):
        self.upload_dir = Path(settings.upload_dir)
        self.max_file_size = settings.max_file_size
        self.allowed_image_types = {"image/jpeg", "image/png", "image/jpg"}
        self.allowed_pdf_types = {"application/pdf"}

    def _generate_unique_filename(self, original_filename: str) -> str:
        """Generate unique filename while preserving extension."""
        ext = Path(original_filename).suffix
        unique_name = f"{uuid.uuid4()}{ext}"
        return unique_name

    def _validate_file(self, file: UploadFile, allowed_types: set) -> None:
        """Validate file type and size."""
        if file.size and file.size > self.max_file_size:
            raise HTTPException(
                status_code=413,
                detail=f"File too large. Maximum size: {self.max_file_size} bytes"
            )
        
        if file.content_type not in allowed_types:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type. Allowed: {', '.join(allowed_types)}"
            )

    async def save_image(self, file: UploadFile) -> str:
        """Save uploaded image file."""
        self._validate_file(file, self.allowed_image_types)
        
        filename = self._generate_unique_filename(file.filename)
        file_path = self.upload_dir / "images" / filename
        
        # Create directory if it doesn't exist
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Save file
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        return f"images/{filename}"

    async def save_pdf(self, file: UploadFile) -> str:
        """Save uploaded PDF file."""
        self._validate_file(file, self.allowed_pdf_types)
        
        filename = self._generate_unique_filename(file.filename)
        file_path = self.upload_dir / "pdfs" / filename
        
        # Create directory if it doesn't exist
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Save file
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        return f"pdfs/{filename}"

    def get_file_url(self, file_path: str) -> str:
        """Get public URL for file."""
        return f"/static/{file_path}"

    def delete_file(self, file_path: str) -> bool:
        """Delete file from filesystem."""
        try:
            full_path = self.upload_dir / file_path
            if full_path.exists():
                full_path.unlink()
                return True
            return False
        except Exception:
            return False


file_service = FileService()

