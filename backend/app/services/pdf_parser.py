import io
import time
import re
from PyPDF2 import PdfReader
from typing import List, Dict, Any

class PDFParser:
    @staticmethod
    def extract_text(file_bytes: bytes) -> Dict[str, Any]:
        start_time = time.time()
        try:
            pdf_file = io.BytesIO(file_bytes)
            reader = PdfReader(pdf_file)
            
            full_text = ""
            pages = []
            total_chars = 0
            
            for page_num, page in enumerate(reader.pages):
                text = page.extract_text()
                if text:
                    text = text.encode('utf-8', errors='ignore').decode('utf-8', errors='ignore')
                    text = re.sub(r'[\x00-\x08\x0b-\x0c\x0e-\x1f\x7f-\x9f]', '', text)
                    text = text.strip()
                    
                    if text:
                        pages.append({
                            "page_number": page_num + 1,
                            "text": text
                        })
                        full_text += f"\n--- Page {page_num + 1} ---\n{text}\n"
                        total_chars += len(text)
            
            if total_chars < 100:
                return {
                    "success": False,
                    "error": "PDF appears to be scanned or contains no extractable text. Please use a text-searchable PDF.",
                    "processing_time": time.time() - start_time
                }
            
            return {
                "success": True,
                "text": full_text,
                "pages": pages,
                "num_pages": len(reader.pages),
                "char_count": total_chars,
                "processing_time": time.time() - start_time
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"PDF parsing error: {str(e)}",
                "processing_time": time.time() - start_time
            }
    
    @staticmethod
    def chunk_text(pages: List[Dict], chunk_size: int = 10) -> List[str]:
        chunks = []
        for i in range(0, len(pages), chunk_size):
            chunk_pages = pages[i:i + chunk_size]
            chunk_text = "\n".join([p["text"] for p in chunk_pages])
            chunks.append(chunk_text)
        return chunks