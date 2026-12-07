import os
import pymupdf as fitz
from backend.app.api.seed import SAMPLE_CANDIDATES

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "sample_resumes")
os.makedirs(OUTPUT_DIR, exist_ok=True)

for candidate in SAMPLE_CANDIDATES:
    # 1. Also save as clean TXT for immediate readability
    txt_filename = candidate["file_name"].replace(".pdf", ".txt")
    txt_path = os.path.join(OUTPUT_DIR, txt_filename)
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(candidate["raw_text"])

    # 2. Save as standard PDF using insert_text line by line
    pdf_filename = candidate["file_name"]
    pdf_path = os.path.join(OUTPUT_DIR, pdf_filename)
    doc = fitz.open()
    page = doc.new_page(width=595, height=842)
    
    y = 50
    for line in candidate["raw_text"].split("\n"):
        if y > 800:
            page = doc.new_page(width=595, height=842)
            y = 50
        page.insert_text((50, y), line, fontsize=10)
        y += 14
        
    doc.save(pdf_path)
    doc.close()
    print(f"Generated: {pdf_filename} and {txt_filename}")

print("Successfully generated all sample candidate resumes!")
