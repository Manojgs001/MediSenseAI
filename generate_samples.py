import os
from PIL import Image, ImageDraw, ImageFont

def generate_sample_prescription(output_path):
    # Create a 800x1100 white sheet with faint border
    img = Image.new("RGB", (800, 1100), color=(250, 252, 255))
    draw = ImageDraw.Draw(img)

    # Header border
    draw.rectangle([(20, 20), (780, 1080)], outline=(180, 200, 220), width=2)
    
    # Clinic Banner
    draw.rectangle([(25, 25), (775, 120)], fill=(230, 240, 255))
    draw.text((40, 40), "CITY HEALTH CLINIC & WELLNESS CENTER", fill=(20, 60, 120))
    draw.text((40, 65), "Dr. Arvind Sharma, M.D. (Internal Medicine)", fill=(40, 50, 60))
    draw.text((40, 85), "Reg. No: MED-98421 | Phone: +91 98765 43210 | 14, Health Park Road", fill=(90, 100, 110))

    # Divider line
    draw.line([(40, 140), (760, 140)], fill=(180, 200, 220), width=2)

    # Patient Details
    draw.text((40, 160), "Patient Name: Robert Jenkins", fill=(30, 30, 30))
    draw.text((450, 160), "Date: 12-Oct-2026", fill=(30, 30, 30))
    draw.text((40, 190), "Age: 62 Yrs  |  Sex: Male", fill=(30, 30, 30))
    draw.text((450, 190), "Diagnosis: Acute Bronchitis & Type 2 Diabetes", fill=(160, 40, 40))

    draw.line([(40, 225), (760, 225)], fill=(200, 210, 220), width=1)

    # Rx Symbol
    draw.text((40, 245), "Rx", fill=(20, 60, 140))

    # Medicines List
    medicines = [
        ("1. Tab. Amoxicillin + Clavulanic Acid (Augmentin) 625mg", 
         "   Dosage: 1 tablet twice daily (Morning & Night) after meals for 5 days",
         "   Purpose: Bacterial respiratory infection"),
        ("2. Tab. Paracetamol (Dolo) 650mg", 
         "   Dosage: 1 tablet as needed for body ache or fever (Max 3/day)",
         "   Purpose: Pain relief and fever control"),
        ("3. Tab. Pantoprazole 40mg", 
         "   Dosage: 1 tablet once daily in the morning BEFORE breakfast",
         "   Purpose: Reduce stomach acidity / ulcer prevention"),
        ("4. Tab. Metformin 500mg", 
         "   Dosage: 1 tablet daily with evening dinner",
         "   Purpose: Regular blood sugar control"),
    ]

    y = 280
    for med, dose, purp in medicines:
        draw.text((50, y), med, fill=(15, 30, 60))
        y += 26
        draw.text((50, y), dose, fill=(40, 40, 40))
        y += 24
        draw.text((50, y), purp, fill=(80, 80, 90))
        y += 45
        draw.line([(50, y - 10), (750, y - 10)], fill=(235, 238, 242), width=1)

    # Doctor's Special Instructions
    y += 10
    draw.text((40, y), "Doctor's Advice & Warnings:", fill=(160, 30, 30))
    y += 30
    draw.text((50, y), "- Complete full course of antibiotics even if feeling better.", fill=(50, 50, 50))
    y += 25
    draw.text((50, y), "- Avoid alcohol consumption while on Amoxicillin and Metformin.", fill=(50, 50, 50))
    y += 25
    draw.text((50, y), "- Stay well hydrated; drink at least 2.5 Liters of water daily.", fill=(50, 50, 50))
    y += 25
    draw.text((50, y), "- Review in clinic after 5 days if cough persists.", fill=(50, 50, 50))

    # Footer and Signature
    draw.line([(40, 980), (760, 980)], fill=(180, 200, 220), width=1)
    draw.text((520, 1000), "Dr. Arvind Sharma", fill=(20, 60, 120))
    draw.text((520, 1025), "[Signature & Medical Seal]", fill=(120, 130, 140))
    draw.text((40, 1025), "Emergency Contact: 108 / Clinic Helpline: 011-23456789", fill=(100, 100, 100))

    img.save(output_path)
    print(f"Generated sample prescription: {output_path}")

def generate_sample_strip(output_path):
    # Create an image resembling a medicine blister pack / box
    img = Image.new("RGB", (800, 500), color=(245, 245, 245))
    draw = ImageDraw.Draw(img)

    # Strip outline
    draw.rectangle([(30, 30), (770, 470)], fill=(255, 255, 255), outline=(150, 160, 170), width=3)
    draw.rectangle([(30, 30), (770, 100)], fill=(220, 50, 40))

    draw.text((50, 50), "Rx - PRESCRIPTION DRUG - CAUTION", fill=(255, 255, 255))
    draw.text((50, 130), "AZITHROMYCIN TABLETS IP 500 mg", fill=(20, 30, 40))
    draw.text((50, 175), "Brand: AZICARE-500", fill=(10, 80, 160))

    draw.line([(50, 215), (750, 215)], fill=(220, 220, 220), width=2)

    draw.text((50, 235), "Each film coated tablet contains:", fill=(60, 60, 60))
    draw.text((50, 260), "Azithromycin Dihydrate IP eq. to Azithromycin anhydrous 500 mg", fill=(40, 40, 40))
    draw.text((50, 290), "Colour: Titanium Dioxide IP", fill=(90, 90, 90))

    draw.text((50, 330), "DOSAGE: As directed by the physician. Take 1 tablet once daily 1 hour before food.", fill=(30, 30, 30))
    draw.text((50, 360), "WARNING: Keep out of reach of children. Store protected from moisture at <= 30 C.", fill=(180, 30, 30))

    draw.text((50, 410), "Batch No: AZ-202611 | Mfd: 01/2026 | Exp: 12/2028 | M.R.P: Rs. 119.50", fill=(90, 90, 90))

    img.save(output_path)
    print(f"Generated sample strip: {output_path}")

if __name__ == "__main__":
    out_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(out_dir, "sample_data")
    os.makedirs(data_dir, exist_ok=True)
    generate_sample_prescription(os.path.join(data_dir, "sample_prescription.png"))
    generate_sample_strip(os.path.join(data_dir, "sample_strip.png"))
