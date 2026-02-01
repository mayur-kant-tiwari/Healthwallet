import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional

app = FastAPI(title="HealthWallet Policy Engine")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- DATA MODELS ---
class UserProfile(BaseModel):
    age: int
    gender: str
    medical_history: List[str]  # e.g., ["Diabetes", "Hypertension"]
    budget: int

class Policy(BaseModel):
    id: str
    company: str
    plan_name: str
    coverage_amount: str
    premium_yearly: int
    waiting_period: str
    copay: str
    benefits: List[str]
    hidden_details: str  # The "No Hidden Clauses" feature
    match_score: float = 0.0
    reason_for_recommendation: str = ""

# --- MOCK DATABASE (12 Realistic Policies) ---
POLICY_DB = [
    {
        "id": "POL_01", "company": "Star Health", "plan_name": "Senior Red Carpet",
        "coverage_amount": "₹10 Lakhs", "premium_yearly": 24000,
        "waiting_period": "2 Years for Pre-existing", "copay": "20% if age > 60",
        "benefits": ["Free Annual Checkup", "Ayush Treatment Cover"],
        "hidden_details": "Cataract surgery limits are capped at ₹20,000 per eye."
    },
    {
        "id": "POL_02", "company": "HDFC Ergo", "plan_name": "Optima Restore",
        "coverage_amount": "₹5 Lakhs", "premium_yearly": 12000,
        "waiting_period": "3 Years", "copay": "None",
        "benefits": ["100% Restore Benefit", "No Claim Bonus 50%"],
        "hidden_details": "Room rent is capped at Single Private Room only."
    },
    {
        "id": "POL_03", "company": "Niva Bupa", "plan_name": "ReAssure 2.0",
        "coverage_amount": "₹1 Crore", "premium_yearly": 18000,
        "waiting_period": "4 Years", "copay": "None",
        "benefits": ["Lock the Clock (Age doesn't increase premium)", "Unlimted Tele-consultation"],
        "hidden_details": "Premium increases drastically if claim ratio exceeds 70%."
    },
    {
        "id": "POL_04", "company": "ICICI Lombard", "plan_name": "iHealth Plus",
        "coverage_amount": "₹5 Lakhs", "premium_yearly": 9500,
        "waiting_period": "2 Years", "copay": "10%",
        "benefits": ["Wellness Program", "Gym Membership Discounts"],
        "hidden_details": "Maternity cover has a 4-year waiting period."
    },
    {
        "id": "POL_05", "company": "Care Health", "plan_name": "Care Supreme",
        "coverage_amount": "₹7 Lakhs", "premium_yearly": 11000,
        "waiting_period": "3 Years", "copay": "None",
        "benefits": ["Unlimited E-Consultation", "Ambulance Cover"],
        "hidden_details": "Robotic surgery is covered only up to 50% of sum insured."
    },
    {
        "id": "POL_06", "company": "Acko", "plan_name": "Platinum Health",
        "coverage_amount": "₹1 Crore", "premium_yearly": 15000,
        "waiting_period": "0 Days (Instant)", "copay": "None",
        "benefits": ["Zero Commissions", "Direct Claim Settlement"],
        "hidden_details": "Only valid in network hospitals (Tier 1 Cities prioritized)."
    },
    {
        "id": "POL_07", "company": "Tata AIG", "plan_name": "Medicare Premier",
        "coverage_amount": "₹20 Lakhs", "premium_yearly": 19000,
        "waiting_period": "2 Years", "copay": "None",
        "benefits": ["Global Cover", "Bariatric Surgery"],
        "hidden_details": "Health checkup coupon is valid only after 2 claim-free years."
    },
    {
        "id": "POL_08", "company": "Aditya Birla", "plan_name": "Activ Health",
        "coverage_amount": "₹10 Lakhs", "premium_yearly": 13500,
        "waiting_period": "3 Years", "copay": "10% mandatory",
        "benefits": ["Chronic Management Program", "Health Coach"],
        "hidden_details": "Co-pay increases to 20% if treated in Zone A cities."
    },
    {
        "id": "POL_09", "company": "Digit", "plan_name": "Digit Comfort",
        "coverage_amount": "₹5 Lakhs", "premium_yearly": 8000,
        "waiting_period": "3 Years", "copay": "None",
        "benefits": ["Simple Claims", "Smartphone Self-Inspection"],
        "hidden_details": "Specific disease waiting period is strictly 24 months."
    },
    {
        "id": "POL_10", "company": "Bajaj Allianz", "plan_name": "Health Guard",
        "coverage_amount": "₹15 Lakhs", "premium_yearly": 16000,
        "waiting_period": "3 Years", "copay": "None",
        "benefits": ["Ayurvedic Cover", "Convalescence Benefit"],
        "hidden_details": "Pre-hospitalization covered only for 60 days."
    },
     {
        "id": "POL_11", "company": "SBI General", "plan_name": "Arogya Premier",
        "coverage_amount": "₹25 Lakhs", "premium_yearly": 21000,
        "waiting_period": "1 Year", "copay": "None",
        "benefits": ["Refill Benefit", "Alternative Treatment"],
        "hidden_details": "Does not cover modern treatments like Stem Cell Therapy."
    },
     {
        "id": "POL_12", "company": "Manipal Cigna", "plan_name": "ProHealth",
        "coverage_amount": "₹50 Lakhs", "premium_yearly": 28000,
        "waiting_period": "2 Years", "copay": "None",
        "benefits": ["Worldwide Emergency Cover", "Healthy Rewards"],
        "hidden_details": "Premium loading applies if BMI > 30."
    }
]

@app.post("/recommend-policies")
async def recommend(user: UserProfile):
    recommendations = []
    
    for p in POLICY_DB:
        policy = p.copy()
        score = 50.0 # Base Score
        reason = "Standard Match"
        
        # 1. AGE LOGIC
        if user.age > 60:
            if "Senior" in policy["plan_name"]:
                score += 30
                reason = "Best suited for Senior Citizens."
            elif policy["copay"] != "None":
                score -= 10 # Seniors hate copay
        
        # 2. MEDICAL HISTORY LOGIC
        has_disease = len(user.medical_history) > 0 and user.medical_history[0] != ""
        
        if has_disease:
            # If sick, prioritize shorter waiting periods
            if "0 Days" in policy["waiting_period"] or "1 Year" in policy["waiting_period"]:
                score += 25
                reason = "Fastest coverage for your pre-existing condition."
            elif "4 Years" in policy["waiting_period"]:
                score -= 20
        else:
            # If healthy, prioritize low premium
            if policy["premium_yearly"] < 12000:
                score += 15
                reason = "Best Value for Money (Healthy Profile)."

        # 3. BUDGET LOGIC
        if policy["premium_yearly"] <= user.budget:
            score += 10
        else:
            score -= 10

        policy["match_score"] = score
        policy["reason_for_recommendation"] = reason
        recommendations.append(policy)

    # Sort by Score (High to Low)
    recommendations.sort(key=lambda x: x["match_score"], reverse=True)
    
    return {
        "best_match": recommendations[0],
        "alternatives": recommendations[1:]
    }

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8004)