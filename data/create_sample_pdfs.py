import os
import pymupdf as fitz
from backend.app.api.seed import SAMPLE_CANDIDATES

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "sample_resumes")
os.makedirs(OUTPUT_DIR, exist_ok=True)

for candidate in SAMPLE_CANDIDATES:
    doc = fitz.open()
    page = doc.new_page(width=595, height=842)  # A4 size
    
    # Title & Header
    rect = fitz.Rect(50, 50, 545, 800)
    page.insert_textbox(rect, candidate["raw_text"], fontsize=11, fontname="helv", color=(0.1, 0.1, 0.1))
    
    pdf_filename = candidate["file_name"]
    output_path = os.path.join(OUTPUT_DIR, pdf_filename)
    doc.save(output_path)
    doc.close()
    print(f"Generated sample PDF: {output_path}")

print("All sample candidate PDFs generated successfully!")
