from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
import pytesseract
from PIL import Image
import io
import re

pytesseract.pytesseract.tesseract_cmd = r'C:\Users\user\AppData\Local\Programs\Tesseract-OCR\tesseract.exe'

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def parse_ocr_text(text: str):
    results = []
    current_month = None # Start with no month

    lines = text.strip().split('\n')
    for line in lines:
        # 1. Check if THIS line contains a date (YYYY-MM)
        # This updates current_month whenever a new date header is found
        date_match = re.search(r'(202\d-\d{2})', line)
        if date_match:
            current_month = date_match.group(1)

        # 2. Match the meter data row
        row = re.match(r'^\s*(\d{2,4})\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)', line)
        
        if row and current_month:
            results.append({
                "room_number": row.group(1),
                "month": current_month, # Uses the most recently found month
                "elec_prev": float(row.group(2)),
                "elec_curr": float(row.group(3)),
                "water_prev": float(row.group(4)),
                "water_curr": float(row.group(5)),
            })

    return results
    
@app.post("/ocr")
async def ocr_image(file: UploadFile = File(...)):
    contents = await file.read()
    image = Image.open(io.BytesIO(contents))
    text = pytesseract.image_to_string(image)
    print("OCR RAW TEXT:", text)
    parsed = parse_ocr_text(text)
    return {"raw": text, "parsed": parsed}