import PyPDF2
import os
import uuid
from typing import List, Dict, Any
from io import BytesIO
import logging

logger = logging.getLogger(__name__)

class PDFService:
    def __init__(self, upload_dir: str):
        self.upload_dir = upload_dir
        os.makedirs(upload_dir, exist_ok=True)
    
    async def extract_text_from_pdf(self, file_content: bytes, filename: str) -> Dict[str, Any]:
        """Extract text from PDF file and return structured data"""
        try:
            file_id = str(uuid.uuid4())
            pdf_reader = PyPDF2.PdfReader(BytesIO(file_content))
            
            pages_text = []
            total_text = ""
            
            for page_num, page in enumerate(pdf_reader.pages):
                try:
                    page_text = page.extract_text()
                    if page_text.strip():
                        pages_text.append({
                            "page_number": page_num + 1,
                            "text": page_text.strip()
                        })
                        total_text += f"\n\nPage {page_num + 1}:\n{page_text.strip()}"
                except Exception as e:
                    logger.warning(f"Error extracting text from page {page_num + 1}: {e}")
                    continue
            
            # Save file for reference
            file_path = os.path.join(self.upload_dir, f"{file_id}_{filename}")
            with open(file_path, "wb") as f:
                f.write(file_content)
            
            return {
                "file_id": file_id,
                "filename": filename,
                "file_path": file_path,
                "pages_processed": len(pages_text),
                "pages_text": pages_text,
                "full_text": total_text.strip(),
                "success": True
            }
            
        except Exception as e:
            logger.error(f"Error processing PDF {filename}: {e}")
            return {
                "file_id": None,
                "filename": filename,
                "error": str(e),
                "success": False
            }
    
    def chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """Split text into overlapping chunks for better vector search"""
        if not text.strip():
            return []
        
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), chunk_size - overlap):
            chunk_words = words[i:i + chunk_size]
            chunk_text = " ".join(chunk_words)
            if chunk_text.strip():
                chunks.append(chunk_text.strip())
        
        return chunks
    
    def validate_pdf_file(self, file_content: bytes, max_size: int) -> Dict[str, Any]:
        """Validate PDF file before processing"""
        if len(file_content) > max_size:
            return {
                "valid": False,
                "error": f"File size exceeds maximum allowed size of {max_size} bytes"
            }
        
        try:
            # Try to read the PDF to validate it
            pdf_reader = PyPDF2.PdfReader(BytesIO(file_content))
            page_count = len(pdf_reader.pages)
            
            if page_count == 0:
                return {
                    "valid": False,
                    "error": "PDF file contains no pages"
                }
            
            return {
                "valid": True,
                "page_count": page_count
            }
            
        except Exception as e:
            return {
                "valid": False,
                "error": f"Invalid PDF file: {str(e)}"
            }