"""
Utility functions for image handling
"""
import os
import uuid
from PIL import Image
from typing import Optional
import shutil

def save_upload_file(upload_file, folder: str = "uploads") -> str:
    """Save uploaded file to specified folder"""
    # Create uploads directory if it doesn't exist
    upload_dir = os.path.join("static", folder)
    os.makedirs(upload_dir, exist_ok=True)
    
    # Generate unique filename
    file_extension = upload_file.filename.split(".")[-1] if "." in upload_file.filename else "jpg"
    unique_filename = f"{uuid.uuid4()}.{file_extension}"
    file_path = os.path.join(upload_dir, unique_filename)
    
    # Save file
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(upload_file.file, buffer)
    
    # Return relative path
    return os.path.join(folder, unique_filename)

def validate_image(file_path: str, max_size_mb: int = 5) -> bool:
    """Validate image file"""
    try:
        # Check file size
        file_size = os.path.getsize(file_path)
        if file_size > max_size_mb * 1024 * 1024:
            return False
        
        # Try to open with PIL
        with Image.open(file_path) as img:
            # Check if it's a valid image
            img.verify()
        
        return True
    except Exception:
        return False

def resize_image(file_path: str, max_width: int = 800, max_height: int = 600) -> str:
    """Resize image to specified dimensions"""
    try:
        with Image.open(file_path) as img:
            # Calculate new dimensions
            img.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)
            
            # Save resized image
            resized_path = file_path.replace(".", "_resized.")
            img.save(resized_path, optimize=True, quality=85)
            
            return resized_path
    except Exception:
        return file_path
