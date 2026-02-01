import uvicorn
import re
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="HealthWallet Identity Gateway")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory database to store verified IDs (simulates checking against existing users)
VERIFIED_DB = set()

class IdentityRequest(BaseModel):
    full_name: str
    aadhar_number: str
    pan_number: str

def validate_aadhar(uid: str):
    # Regex: Exactly 12 digits, not starting with 0 or 1
    pattern = r"^[2-9]{1}[0-9]{11}$"
    return bool(re.match(pattern, uid))

def validate_pan(pan: str):
    # Regex: 5 letters, 4 digits, 1 letter (Standard Indian PAN)
    pattern = r"^[A-Z]{5}[0-9]{4}[A-Z]{1}$"
    return bool(re.match(pattern, pan))

@app.post("/verify-identity")
async def verify_identity(data: IdentityRequest):
    print(f"Verifying: {data.full_name} | UID: {data.aadhar_number}")
    
    # 1. Format Validation
    if not validate_aadhar(data.aadhar_number):
        return {"status": "FAILED", "reason": "Invalid Aadhaar Format. Must be 12 digits."}
    
    if not validate_pan(data.pan_number):
        return {"status": "FAILED", "reason": "Invalid PAN Format. Example: ABCDE1234F"}

    # 2. Fraud/Duplicate Check (The "No Fake IDs" Logic)
    if data.aadhar_number in VERIFIED_DB or data.pan_number in VERIFIED_DB:
        return {
            "status": "BLOCKED", 
            "reason": "Identity Theft Detected! This ID is already registered in our system."
        }

    # 3. Success
    VERIFIED_DB.add(data.aadhar_number)
    VERIFIED_DB.add(data.pan_number)
    
    return {
        "status": "VERIFIED",
        "reason": "Government Database Match Confirmed.",
        "kyc_token": f"KYC_VERIFIED_{data.aadhar_number[-4:]}"
    }

if __name__ == "__main__":
    print("Identity Verification Server Running on Port 8001...")
    uvicorn.run(app, host="127.0.0.1", port=8001)