import uvicorn
import random
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="HealthWallet AI - Advanced Logic")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 1. EXPANDED DATA MODEL
class AdvancedRequest(BaseModel):
    user_id: str
    age: int
    gender: str
    condition: str
    amount: float

# 2. DISEASE DATABASE (Base Risk Scores)
DISEASE_DB = {
    # Critical Emergencies (High Base Risk)
    "heart attack": 0.90, "cardiac arrest": 0.95, "stroke": 0.88,
    "brain hemorrhage": 0.92, "severe burns": 0.85, "road accident": 0.90,
    
    # Serious Inpatient (Medium-High Risk)
    "dengue": 0.65, "malaria": 0.60, "pneumonia": 0.70, 
    "appendicitis": 0.75, "kidney stone": 0.60, "fracture": 0.55,
    "covid-19": 0.65, "typhoid": 0.55,
    
    # Routine / Outpatient (Low Risk)
    "viral fever": 0.20, "flu": 0.15, "migraine": 0.10, 
    "skin allergy": 0.10, "food poisoning": 0.30, "checkup": 0.05
}

@app.post("/analyze-claim")
async def analyze_claim(req: AdvancedRequest):
    print(f"Analyzing: {req.condition} | Age: {req.age} | Gender: {req.gender}")
    
    # --- STEP 1: CALCULATE RISK SCORE ---
    
    # A. Get Base Score from Database (Default to 0.3 if unknown)
    condition_lower = req.condition.lower()
    base_score = 0.3
    
    # specific string matching from DB
    for key, score in DISEASE_DB.items():
        if key in condition_lower:
            base_score = score
            break
            
    # B. Age Factor Adjustment
    # Older patients have higher risk/urgency
    age_modifier = 0.0
    if req.age > 50: age_modifier += 0.10
    if req.age > 70: age_modifier += 0.15
    if req.age < 10: age_modifier += 0.05 # Pediatric care is sensitive
    
    # C. Gender Specific Adjustments (Example Logic)
    gender_modifier = 0.0
    if req.gender.lower() == "female" and any(x in condition_lower for x in ["breast", "pregnancy", "maternity"]):
        gender_modifier += 0.10
        
    # Final Score Calculation (Capped at 0.99)
    final_risk_score = min(base_score + age_modifier + gender_modifier, 0.99)
    final_risk_score = round(final_risk_score, 2)

    # --- STEP 2: DECIDE PAYOUT (SPLIT PAYMENT LOGIC) ---
    
    approval_status = "REJECTED"
    immediate_payout_percent = 0
    message = "Standard verification required."
    
    if final_risk_score >= 0.80:
        # CRITICAL: Pay almost everything now
        approval_status = "INSTANT_APPROVAL"
        immediate_payout_percent = 90
        message = "CRITICAL CONDITION DETECTED. Immediate funds released."
        
    elif final_risk_score >= 0.50:
        # SERIOUS: Pay half now, half later
        approval_status = "PARTIAL_APPROVAL"
        immediate_payout_percent = 50
        message = "High probability claim. 50% released for admission."
        
    elif final_risk_score >= 0.20:
        # ROUTINE: Small advance only
        approval_status = "STANDARD_PROCESS"
        immediate_payout_percent = 20
        message = "Routine claim. Token amount released. Verification pending."
        
    else:
        # LOW RISK: No immediate pay
        approval_status = "VERIFICATION_REQUIRED"
        immediate_payout_percent = 0
        message = "Low urgency. Full manual verification required."

    # Calculate actual amounts
    amount_now = (immediate_payout_percent / 100) * req.amount
    amount_later = req.amount - amount_now

    return {
        "risk_score": final_risk_score,
        "status": approval_status,
        "payout_now": amount_now,
        "payout_later": amount_later,
        "percent_now": immediate_payout_percent,
        "message": message,
        "approval_id": f"HW-{random.randint(10000, 99999)}"
    }

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)