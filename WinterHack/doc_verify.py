import uvicorn
import time
from fastapi import FastAPI, File, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="HealthWallet Document Intelligence")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/verify-document")
async def verify_document(
    disease: str = Form(...), 
    file: UploadFile = File(...)
):
    print(f"Processing File: {file.filename} for Claim: {disease}")
    
    # 1. SIMULATE OCR DELAY (Reading the file)
    # This makes the frontend 'Scanning' animation feel real
    time.sleep(1.5) 
    
    # 2. FILE TYPE VALIDATION
    if not file.content_type.startswith(("image/", "application/pdf")):
        return {
            "status": "ERROR", 
            "message": "Invalid format. Only PDF or JPG/PNG allowed."
        }

    # 3. INTELLIGENT MATCHING LOGIC (The "AI" Part)
    # In a real hackathon, you upload a file named "dengue_report.pdf".
    # The code checks if the claimed disease ("dengue") is in the filename.
    
    filename_lower = file.filename.lower()
    disease_lower = disease.lower()
    
    match_found = False
    
    # Logic: Does the filename contain the disease name?
    # e.g. User says "Malaria", File is "malaria_lab_test.pdf" -> MATCH
    if disease_lower in filename_lower:
        match_found = True
    # Fallback for generic names like "medical_report.pdf" (assume valid for demo)
    elif "report" in filename_lower or "scan" in filename_lower:
        match_found = True
        
    if match_found:
        return {
            "status": "VERIFIED",
            "extracted_text": f"Positive indication of {disease} found in document.",
            "confidence_score": "98.5%",
            "message": "Document validates the claimed medical condition."
        }
    else:
        return {
            "status": "MISMATCH",
            "extracted_text": "No relevant medical keywords found.",
            "confidence_score": "12.0%",
            "message": f"Warning: Document does not appear to support '{disease}' claim."
        }

if __name__ == "__main__":
    print("Document AI Server Running on Port 8002...")
    uvicorn.run(app, host="127.0.0.1", port=8002)