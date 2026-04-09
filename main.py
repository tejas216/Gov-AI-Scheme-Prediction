from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import json, os
from dotenv import load_dotenv
import google.generativeai as genai

# Load env
load_dotenv()

# Gemini (FIXED MODEL)
genai.configure(api_key=os.getenv("AIzaSyAA3fRAx7lFxc_bIrwY93WD7QeLtSa6dTA"))
model = genai.GenerativeModel("gemini-pro")

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class User(BaseModel):
    age: int
    income: int
    category: str
    gender: str
    occupation: str
    state: str
    documents: list

# Load schemes
with open("schemes.json") as f:
    schemes = json.load(f)

# AI
def generate_ai(user, eligible):
    try:
        prompt = f"""
User Profile:
Age: {user.age}
Income: {user.income}
Category: {user.category}
Gender: {user.gender}
Occupation: {user.occupation}

Eligible Schemes:
{eligible}

Explain best scheme, benefits, and next steps clearly.
"""
        res = model.generate_content(prompt)
        return res.text
    except Exception as e:
        print("AI ERROR:", e)
        return "AI unavailable"

@app.post("/analyze")
def analyze(user: User):

    eligible_schemes = []
    all_details = []

    for s in schemes:

        # ❌ Skip if income not eligible
        if user.income > s.get("max_income", 999999999):
            continue

        # ❌ Skip if occupation mismatch
        if s["occupation"] != "All" and s["occupation"] != user.occupation:
            continue

        required_docs = s["documents"]

        missing_docs = [doc for doc in required_docs if doc not in user.documents]

        # ✅ ELIGIBLE SCHEME
        scheme_data = {
            "scheme": s["name"],
            "eligible": True,
            "benefits": s["benefits"],
            "documents_required": required_docs,
            "missing_documents": missing_docs,
            "steps": s["steps"],
            "status": "Complete" if not missing_docs else "Incomplete"
        }

        eligible_schemes.append(s["name"])
        all_details.append(scheme_data)

    return {
        "eligible_schemes": eligible_schemes,
        "details": all_details,
        "ai_response": generate_ai(user, eligible_schemes)
    }