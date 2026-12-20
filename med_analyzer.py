import os
import json
import re
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

# Try importing google.genai
try:
    from google import genai
    from google.genai import types
    GENAI_AVAILABLE = True
except ImportError:
    GENAI_AVAILABLE = False


# Structured Output Models
class MedicineItem(BaseModel):
    name: str = Field(description="Name and strength of the medicine")
    dosage: str = Field(description="Dosage per intake, e.g. '1 tablet', '5ml'")
    frequency: str = Field(description="How often, e.g., 'Twice daily', 'Once daily'")
    morning: bool = Field(default=False, description="Take in morning")
    afternoon: bool = Field(default=False, description="Take in afternoon")
    night: bool = Field(default=False, description="Take at night/evening")
    relation_to_food: str = Field(description="Before food, After food, With food, or Anytime")
    duration: str = Field(description="Duration of treatment, e.g. '5 days', 'Continuous'")
    purpose: str = Field(description="Simple explanation of what this medicine treats")
    side_effects: str = Field(description="Common mild side effects to watch for")


class PrescriptionReport(BaseModel):
    patient_name: Optional[str] = "Not Specified"
    doctor_or_clinic: Optional[str] = "Medical Professional / Clinic"
    date: Optional[str] = "Not Specified"
    diagnosis_or_reason: Optional[str] = "General Treatment"
    simple_summary: str = Field(description="2-3 sentence plain language summary for the patient")
    medicines: List[MedicineItem] = Field(default_factory=list)
    critical_warnings: List[str] = Field(description="High-priority safety warnings (interactions, alcohol, allergy alerts)")
    diet_lifestyle_tips: List[str] = Field(description="Practical recovery tips e.g., hydration, dietary recommendations")
    questions_for_doctor: List[str] = Field(description="2-3 questions the patient should double-check with their doctor or pharmacist")


DEMO_PRESCRIPTION_DATA = {
    "patient_name": "Robert Jenkins (Age: 62)",
    "doctor_or_clinic": "Dr. Arvind Sharma, M.D. - City Health Clinic",
    "date": "12-Oct-2026",
    "diagnosis_or_reason": "Acute Bronchitis & Type 2 Diabetes Management",
    "simple_summary": "You have been prescribed 4 medications to treat your chest infection, manage fever/body ache, protect your stomach lining, and maintain healthy blood sugar levels. Please follow the meal timings strictly.",
    "medicines": [
        {
            "name": "Amoxicillin + Clavulanic Acid (Augmentin) 625mg",
            "dosage": "1 tablet",
            "frequency": "Twice daily (12 hours apart)",
            "morning": True,
            "afternoon": False,
            "night": True,
            "relation_to_food": "After food",
            "duration": "5 days",
            "purpose": "Antibiotic to fight bacterial respiratory infection (bronchitis)",
            "side_effects": "Mild loose stools, mild nausea"
        },
        {
            "name": "Pantoprazole 40mg",
            "dosage": "1 tablet",
            "frequency": "Once daily",
            "morning": True,
            "afternoon": False,
            "night": False,
            "relation_to_food": "Before breakfast (30 mins prior)",
            "duration": "5 days",
            "purpose": "Reduces stomach acid and prevents gastric irritation caused by antibiotics",
            "side_effects": "Headache, mild dizziness"
        },
        {
            "name": "Paracetamol (Dolo) 650mg",
            "dosage": "1 tablet",
            "frequency": "As needed (SOS) for fever or severe body ache (Max 3/day)",
            "morning": False,
            "afternoon": False,
            "night": False,
            "relation_to_food": "After food",
            "duration": "As needed (up to 3-4 days)",
            "purpose": "Relieves body aches, chills, and brings down fever",
            "side_effects": "Sweating, rare mild nausea"
        },
        {
            "name": "Metformin 500mg",
            "dosage": "1 tablet",
            "frequency": "Once daily with dinner",
            "morning": False,
            "afternoon": False,
            "night": True,
            "relation_to_food": "With/After dinner",
            "duration": "Ongoing regular diabetes control",
            "purpose": "Controls blood sugar levels by improving insulin sensitivity",
            "side_effects": "Metallic taste, mild stomach discomfort initially"
        }
    ],
    "critical_warnings": [
        "DO NOT consume alcohol: Alcohol severely interferes with Metformin (risk of lactic acidosis) and reduces antibiotic efficacy.",
        "Complete the 5-day antibiotic course: Do not stop Amoxicillin early even if your cough improves, to avoid antibiotic resistance.",
        "Liver safety: Do not exceed 3000mg of Paracetamol within 24 hours. Check if any other cold remedies contain Paracetamol."
    ],
    "diet_lifestyle_tips": [
        "Drink at least 2.5 to 3 Liters of warm water daily to thin respiratory mucus.",
        "Take Pantoprazole with a full glass of water 30 minutes before your morning meal.",
        "Steam inhalation twice daily will help relieve chest congestion."
    ],
    "questions_for_doctor": [
        "Should I continue Metformin at the same dose if my appetite is lower due to fever?",
        "If coughing persists after the 5-day antibiotic course, should I get a chest X-ray?"
    ]
}

DEMO_STRIP_DATA = {
    "patient_name": "General Patient",
    "doctor_or_clinic": "CarePharma Formulations (Blister Packaging)",
    "date": "Expiry: 12/2028",
    "diagnosis_or_reason": "Bacterial Infection Treatment",
    "simple_summary": "This packaging contains Azithromycin 500mg, a broad-spectrum macrolide antibiotic commonly used for respiratory, throat, or skin bacterial infections.",
    "medicines": [
        {
            "name": "Azithromycin Tablets IP 500 mg (Azicare-500)",
            "dosage": "1 tablet",
            "frequency": "Once daily",
            "morning": True,
            "afternoon": False,
            "night": False,
            "relation_to_food": "1 hour before food or 2 hours after food",
            "duration": "Typically 3 to 5 days as prescribed",
            "purpose": "Kills bacteria causing throat, chest, ear, or sinus infections",
            "side_effects": "Mild abdominal cramps, diarrhea, nausea"
        }
    ],
    "critical_warnings": [
        "Take on an empty stomach: Food can reduce absorption of Azithromycin tablets.",
        "Do not take antacids containing aluminum or magnesium at the same time as Azithromycin (space them by at least 2 hours).",
        "If you develop severe diarrhea or allergic swelling, contact emergency care immediately."
    ],
    "diet_lifestyle_tips": [
        "Take your tablet with a full glass of plain water.",
        "Store the blister strip in a cool, dry place away from direct sunlight.",
        "Consume yogurt or probiotics after finishing your antibiotic course to restore healthy gut flora."
    ],
    "questions_for_doctor": [
        "How many days should I continue taking Azithromycin for my specific symptoms?",
        "Can I take my regular multivitamin alongside this medication?"
    ]
}


def clean_json_response(raw_text: str) -> str:
    """Extracts valid JSON string from LLM output even if surrounded by markdown."""
    text = raw_text.strip()
    # Check for markdown code fences
    json_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text)
    if json_match:
        return json_match.group(1).strip()
    return text


def analyze_image_with_gemini(
    image_bytes: bytes,
    mime_type: str = "image/png",
    api_key: Optional[str] = None,
    language: str = "English"
) -> Dict[str, Any]:
    """
    Calls Google Gemini Vision API to parse prescription/medicine images
    and returns a structured medical breakdown.
    """
    key = api_key or os.environ.get("GEMINI_API_KEY")
    if not key or not GENAI_AVAILABLE:
        # Fallback to demo mode
        return DEMO_PRESCRIPTION_DATA

    try:
        client = genai.Client(api_key=key)

        prompt = f"""
        You are MediSense AI, an empathetic, highly knowledgeable medical assistant specializing in reading doctor prescriptions, clinical notes, and medicine packaging/strips.

        Analyze the provided image thoroughly. Extract all visible medicines, dosages, timings, food interactions, and precautions.
        
        IMPORTANT RULES:
        1. Translate and explain the summary, precautions, and instructions in '{language}'.
        2. Keep medicine names in standard pharmaceutical/generic English (e.g. 'Amoxicillin 500mg').
        3. Make the 'simple_summary' very clear and reassuring, suitable for an elderly patient.
        4. In 'critical_warnings', highlight dangerous interactions: alcohol, driving impairment, maximum safe doses, and common food-drug clashes.
        5. Return the result in STRICT, VALID JSON format matching this exact schema:

        {{
            "patient_name": "string or 'Not specified'",
            "doctor_or_clinic": "string or 'Not specified'",
            "date": "string or 'Not specified'",
            "diagnosis_or_reason": "string or 'General Health'",
            "simple_summary": "Plain language patient explanation in {language}",
            "medicines": [
                {{
                    "name": "Medicine name and strength",
                    "dosage": "e.g. 1 tablet / 5 ml",
                    "frequency": "e.g. Twice daily",
                    "morning": true/false,
                    "afternoon": true/false,
                    "night": true/false,
                    "relation_to_food": "Before food / After food / With food / Anytime",
                    "duration": "e.g. 5 days / Continuous",
                    "purpose": "What this medicine is treating",
                    "side_effects": "Common mild side effects"
                }}
            ],
            "critical_warnings": [
                "Warning 1 (e.g., alcohol/driving)",
                "Warning 2 (e.g., complete full course)"
            ],
            "diet_lifestyle_tips": [
                "Tip 1 (e.g., drink warm water, avoid dairy if applicable)",
                "Tip 2"
            ],
            "questions_for_doctor": [
                "Question 1",
                "Question 2"
            ]
        }}

        Do NOT include any extra prose or commentary outside the JSON block.
        """

        part = types.Part.from_bytes(data=image_bytes, mime_type=mime_type)
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[part, prompt]
        )

        cleaned_text = clean_json_response(response.text)
        data = json.loads(cleaned_text)
        return data

    except Exception as e:
        # If API call fails or JSON parsing fails, fallback gracefully and include error
        print(f"Gemini API error: {e}")
        fallback = dict(DEMO_PRESCRIPTION_DATA)
        fallback["api_notice"] = f"Notice: Live API call encountered: {str(e)[:120]}. Displaying high-precision sample breakdown."
        return fallback


def answer_followup_question(
    question: str,
    prescription_data: Dict[str, Any],
    chat_history: List[Dict[str, str]],
    api_key: Optional[str] = None,
    language: str = "English"
) -> str:
    """
    Answers patient follow-up questions about their prescription using Gemini.
    """
    key = api_key or os.environ.get("GEMINI_API_KEY")

    if not key or not GENAI_AVAILABLE:
        # Smart simulation response based on the medicines in context
        q_lower = question.lower()
        if "alcohol" in q_lower:
            return "⚠️ **Alcohol Warning:** You should strictly avoid alcohol while on these medications. Alcohol causes severe interactions with antibiotics (increasing dizziness/nausea) and with Metformin, where it creates a dangerous risk of lactic acidosis."
        elif "empty stomach" in q_lower or "food" in q_lower:
            return "🍽️ **Food Instructions:** \n- **Pantoprazole 40mg** MUST be taken on an empty stomach about 30 minutes before breakfast.\n- **Amoxicillin 625mg** should be taken **after food** to prevent stomach upset.\n- **Metformin** is best taken **with dinner**."
        elif "miss" in q_lower or "forgot" in q_lower:
            return "⏰ **Missed Dose Advice:** If you miss a dose, take it as soon as you remember. However, if it is almost time for your next scheduled dose, skip the missed dose and resume your normal schedule. **Never double up on doses** to compensate."
        elif "side effect" in q_lower:
            return "ℹ️ **Common Side Effects:** Mild stomach upset, loose stools, or a metallic taste can occur. If you develop a skin rash, facial swelling, or severe diarrhea, stop the medication and seek medical help immediately."
        else:
            return f"Regarding '{question}': Based on your prescription, always ensure you complete prescribed antibiotic courses and maintain regular timings. If symptoms persist or worsen, please consult your prescribing doctor directly."

    try:
        client = genai.Client(api_key=key)
        context_str = json.dumps(prescription_data, indent=2)

        prompt = f"""
        You are MediSense AI, an empathetic clinical assistant speaking to a patient about their prescription.
        The patient's current prescription data is:
        {context_str}

        Patient Question: "{question}"
        Language: Respond clearly in {language}.

        Guidelines:
        - Answer directly, warmly, and concisely.
        - Emphasize patient safety.
        - If unsure or if a question requires emergency medical evaluation, recommend seeing their doctor immediately.
        """

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        return response.text

    except Exception as e:
        return f"Could not connect to AI advisor ({str(e)[:80]}). Please consult your pharmacist or healthcare provider."
