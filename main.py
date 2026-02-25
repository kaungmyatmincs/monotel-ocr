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
    
    month_match = re.search(r'Month[:\s]+([\d]{4}-[\d]{2})', text, re.IGNORECASE)
    month = month_match.group(1) if month_match else None

    lines = text.strip().split('\n')
    for line in lines:
        # Match lines that start with a room number (e.g. 101, 102)
        row = re.match(r'^\s*(\d{2,4})\s+([\d]+)\s+([\d]+)\s+([\d]+)\s+([\d]+)', line)
        if row:
            results.append({
                "room_number": row.group(1),
                "month": month,
                "elec_prev": int(row.group(2)),
                "elec_curr": int(row.group(3)),
                "water_prev": int(row.group(4)),
                "water_curr": int(row.group(5)),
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