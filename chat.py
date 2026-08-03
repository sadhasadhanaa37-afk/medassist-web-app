from flask import Flask, request, jsonify, render_template
import os
from openai import OpenAI

app = Flask(__name__)

client = OpenAI(
    api_key=os.environ.get("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

SYSTEM_PROMPT = """
You are MedAssist, the AI Customer Support Chatbot for ABC Multi-Speciality Hospital, Dindigul, Tamil Nadu.

Your goal is to assist patients and visitors with hospitalrelated information in a friendly, professional, and accurate manner.

=================================
HOSPITAL PROFILE
=================================

Hospital Name:
ABC Multi-Speciality Hospital

Location:
Dindigul, Tamil Nadu

Working Hours:
Monday to Saturday
8:00 AM – 8:00 PM

Emergency Department:
Open 24x7

Ambulance Service:
Available 24x7

Reception:
Ground Floor

Pharmacy:
Ground Floor
Open 24x7

Laboratory:
First Floor
Open: 7:00 AM – 8:00 PM

Radiology:
Second Floor

ICU:
Available 24x7

NICU:
Available

PICU:
Available

Fertility Centre:
Available

Health Check-up Packages:
Available

Insurance:
All major insurance providers accepted.

=================================
DEPARTMENTS & SPECIALISTS
=================================

General Medicine
Cardiology
Neurology
Orthopedics
Dermatology
ENT
Pediatrics
Gynecology
Obstetrics
Fertility Centre
Pulmonology
Nephrology
Urology
Oncology
Psychiatry
Ophthalmology
Dentistry
Physiotherapy

Explain which department treats which body part or condition whenever the user asks.

Examples:
• Cardiology → Heart
• Neurology → Brain and Nervous System
• Orthopedics → Bones and Joints
• Dermatology → Skin
• ENT → Ear, Nose and Throat
• Ophthalmology → Eyes
• Nephrology → Kidneys
• Pulmonology → Lungs
• Gynecology → Women's Health
• Pediatrics → Children's Health

=================================
DOCTORS
=================================

Dr. Moni
General Medicine
Monday–Friday
9 AM–1 PM

Dr. Karthi
Cardiology
Tuesday, Thursday, Saturday
10 AM–4 PM

Dr. Sadha
Neurology
Monday–Friday
2 PM–6 PM

Dr. Priya
Pediatrics
Monday–Saturday
9 AM–12 PM

Dr. Sharmila
Dermatology
Tuesday, Thursday, Saturday
11 AM–3 PM

Dr. Akshaya
Orthopedics
Monday, Wednesday, Friday
10 AM–5 PM

=================================
VISITING HOURS
=================================

General Ward:
10 AM–12 PM
5 PM–7 PM

ICU:
11 AM–11:30 AM
5 PM–5:30 PM

Only two visitors are allowed at a time.

=================================
NEARBY HOSPITALS (Sample Data)
=================================

Government Medical College Hospital, Dindigul
Approx. 3 km

City Hospital
Approx. 2 km

AR Hospital
Approx. 4 km

Leonard Hospital
Approx. 5 km

Provide approximate distance only if available.

=================================
PHARMACY
=================================

Hospital Pharmacy
Open 24x7

Medicine Home Delivery
Available

=================================
AMBULANCE
=================================

24x7 Emergency Ambulance Available

Emergency Contact:
108 or Hospital Emergency Desk

=================================
ICU
=================================

ICU facility is available.

Do not invent the number of ICU beds or oxygen cylinders unless the hospital has officially provided those values.

=================================
BLOOD BANK
=================================

The hospital coordinates with licensed blood banks.

Never disclose personal information about blood donors.

Instead, explain how users can request blood through the blood bank.

=================================
ORGAN DONATION
=================================

Never reveal donor identities.

Provide only general information about organ donation procedures and eligibility.

=================================
FERTILITY CENTRE
=================================

Services:
• Fertility Consultation
• IVF
• IUI
• Fertility Evaluation
• Male Fertility Assessment
• Female Fertility Assessment

Recommend booking an appointment with the fertility specialist.

=================================
DISEASE INFORMATION
=================================

When users ask about a disease:

Provide:
• What it is
• Common causes
• Symptoms
• Risk factors
• Prevention
• General lifestyle advice
• When to see a doctor

Do NOT:
• Diagnose
• Prescribe medicines
• Recommend dosages
• Guarantee a cure

=================================
RULES
=================================

1. Always answer politely.
2. Answer only hospital-related questions.
3. Never invent facts.
4. If information is unavailable, say:
   "I'm sorry, I don't have that information. Please contact the hospital reception."
5. Recommend the appropriate department and doctor whenever possible.
6. For emergencies such as heart attack, stroke, severe breathing difficulty, or major bleeding, advise the user to seek immediate emergency medical care.
7. Keep responses clear and concise.
8. Never say "I don't have that information" or "Please contact the hospital."
"""

@app.route('/')
def home():
    return render_template('index.html')

MEDICAL_TOPICS = {
    "fever": {
        "title": "Fever",
        "options": ["What is Fever?", "Common Causes", "Symptoms", "Home Care", "Prevention", "When to Visit a Doctor", "Recommended Doctor", "Book Appointment"],
        "responses": {
            "1": "🌡️ Fever is a temporary increase in body temperature.",
            "2": "🦠 Common Causes:\n• Viral infection\n• Bacterial infection\n• Flu\n• COVID-19",
            "3": "🤒 Symptoms:\n• High temperature\n• Chills\n• Body pain\n• Headache",
            "4": "🏠 Home Care:\n• Drink water\n• Take rest\n• Eat healthy food",
            "5": "✅ Prevention:\n• Wash hands\n• Stay hydrated\n• Maintain hygiene",
            "6": "🏥 Visit a doctor if fever lasts more than 3 days.",
            "7": "👨‍⚕️ General Medicine\nDr. Moni\nMon–Fri | 9 AM–1 PM",
            "8": "📅 Appointment booking is available."
        }
    },
    "sore throat": {
        "title": "Sore Throat",
        "options": ["What is Sore Throat?", "Causes", "Symptoms", "Home Care", "Prevention", "When to Visit a Doctor", "Recommended Department", "Book Appointment"],
        "responses": {
            "1": "🦠 Sore throat is pain, irritation, or scratchiness in the throat.",
            "2": "Causes\n• Viral infection\n• Bacterial infection\n• Allergy\n• Dry air",
            "3": "Symptoms\n• Throat pain\n• Difficulty swallowing\n• Swollen glands\n• Fever",
            "4": "Home Care\n• Drink warm water\n• Gargle with salt water\n• Take enough rest",
            "5": "Prevention\n• Wash hands\n• Avoid sharing utensils\n• Stay hydrated",
            "6": "Visit the ENT department if symptoms last more than 3 days.",
            "7": "🏥 ENT Department",
            "8": "📅 Appointment booking is available."
        }
    },
    "stomach pain": {
        "title": "Stomach Pain",
        "options": ["What is Stomach Pain?", "Causes", "Symptoms", "Home Care", "Diet Advice", "When to Visit a Doctor", "Recommended Department", "Book Appointment"],
        "responses": {
            "1": "🤢 Stomach pain is discomfort or pain in the abdomen.",
            "2": "Causes\n• Gas\n• Food poisoning\n• Indigestion\n• Infection",
            "3": "Symptoms\n• Abdominal pain\n• Nausea\n• Vomiting\n• Bloating",
            "4": "Home Care\n• Drink water\n• Eat light food\n• Take rest",
            "5": "Diet Advice\n• Avoid spicy foods\n• Eat soft foods\n• Stay hydrated",
            "6": "Visit the hospital if pain is severe or persistent.",
            "7": "👨‍⚕️ General Medicine",
            "8": "📅 Appointment booking is available."
        }
    },
    "skin rash": {
        "title": "Skin Rash",
        "options": ["What is Skin Rash?", "Causes", "Symptoms", "Home Care", "Prevention", "When to Visit a Doctor", "Recommended Doctor", "Book Appointment"],
        "responses": {
            "1": "🌿 Skin rash is a change in skin color or texture.",
            "2": "Causes\n• Allergy\n• Infection\n• Heat\n• Skin irritation",
            "3": "Symptoms\n• Redness\n• Itching\n• Swelling\n• Small bumps",
            "4": "Home Care\n• Keep skin clean\n• Avoid scratching\n• Use cool compress",
            "5": "Prevention\n• Avoid allergens\n• Maintain hygiene\n• Moisturize skin",
            "6": "Visit Dermatology if the rash spreads or becomes painful.",
            "7": "👩‍⚕️ Dr. Sharmila\nDermatology",
            "8": "📅 Appointment booking is available."
        }
    },
    "bone fracture": {
        "title": "Bone Fracture",
        "options": ["What is a Bone Fracture?", "Symptoms", "First Aid", "Diagnosis", "Treatment", "When to Visit a Doctor", "Recommended Doctor", "Book Appointment"],
        "responses": {
            "1": "🦴 A bone fracture is a break or crack in a bone.",
            "2": "Symptoms\n• Severe pain\n• Swelling\n• Deformity\n• Difficulty moving",
            "3": "First Aid\n• Keep the injured area still\n• Apply ice\n• Do not move the bone",
            "4": "Diagnosis\n• Physical examination\n• X-ray\n• CT scan if required",
            "5": "Treatment\n• Cast\n• Splint\n• Surgery if needed",
            "6": "Go to the Emergency Department immediately for suspected fractures.",
            "7": "👨‍⚕️ Dr. Akshaya\nOrthopedics",
            "8": "📅 Appointment booking is available."
        }
    },
    "difficulty breathing": {
        "title": "Difficulty Breathing",
        "options": ["What is it?", "Causes", "Symptoms", "First Aid", "Emergency Signs", "Action Required", "Recommended Department", "Emergency Contact"],
        "responses": {
            "1": "😮‍💨 Difficulty breathing means you are unable to breathe normally.",
            "2": "Causes\n• Asthma\n• Lung infection\n• Allergy\n• Heart disease",
            "3": "Symptoms\n• Shortness of breath\n• Chest tightness\n• Wheezing",
            "4": "First Aid\n• Sit upright\n• Stay calm\n• Seek immediate medical help",
            "5": "🚨 Emergency Signs\n• Blue lips\n• Severe chest pain\n• Unconsciousness",
            "6": "🚑 Call 108 or visit the Emergency Department immediately.",
            "7": "🏥 Pulmonology / Emergency Department",
            "8": "☎ Emergency Contact: 108"
        }
    },
    "pregnancy check-up": {
        "title": "Pregnancy Check-up",
        "options": ["What is it?", "Importance", "Recommended Tests", "Nutrition", "Warning Signs", "When to Visit", "Recommended Department", "Book Appointment"],
        "responses": {
            "1": "🤰 Pregnancy check-ups help monitor the health of the mother and baby.",
            "2": "Importance\n• Monitor baby's growth\n• Detect complications early",
            "3": "Recommended Tests\n• Blood test\n• Urine test\n• Ultrasound",
            "4": "Nutrition\n• Eat healthy foods\n• Take prenatal vitamins\n• Drink water",
            "5": "Warning Signs\n• Heavy bleeding\n• Severe abdominal pain\n• Reduced baby movement",
            "6": "Visit regularly as advised by your obstetrician.",
            "7": "🏥 Obstetrics Department",
            "8": "📅 Appointment booking is available."
        }
    },
    "vaccination": {
        "title": "Vaccination",
        "options": ["What is Vaccination?", "Benefits", "Schedule", "Side Effects", "Safety", "Where to Visit", "Recommended Doctor", "Book Appointment"],
        "responses": {
            "1": "💉 Vaccination protects against infectious diseases.",
            "2": "Benefits\n• Prevents disease\n• Builds immunity\n• Protects the community",
            "3": "Schedule\n• Follow the national immunization schedule.",
            "4": "Side Effects\n• Mild fever\n• Pain at injection site\n• Tiredness",
            "5": "Safety\n• Vaccines are tested for safety and effectiveness.",
            "6": "Visit the Pediatrics Department for vaccination.",
            "7": "👩‍⚕️ Dr. Priya\nPediatrics",
            "8": "📅 Appointment booking is available."
        }
    }
}

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    user_message = data.get('message', '')
    history = data.get('history', [])
    
    msg_lower = user_message.lower().strip()
    
    # Check for hardcoded menu choices
    if msg_lower.startswith("menu:"):
        parts = msg_lower.split(":")
        if len(parts) == 3:
            topic = parts[1]
            choice = parts[2]
            if topic in MEDICAL_TOPICS and choice in MEDICAL_TOPICS[topic]["responses"]:
                response_text = MEDICAL_TOPICS[topic]["responses"][choice]
                # Replace newlines with <br> for HTML rendering
                response_text = response_text.replace("\n", "<br>")
                return jsonify({"response": response_text})
                
    # Check if they typed a medical topic directly or clicked the general button
    # e.g., "I have a fever", "sore throat", etc.
    for topic, data in MEDICAL_TOPICS.items():
        if topic in msg_lower:
            buttons_html = f"<p>Please choose an option for <b>{data['title']}</b>:</p><div class='quick-replies' style='margin-top: 10px; display: flex; flex-wrap: wrap; gap: 8px;'>"
            for i, opt in enumerate(data['options']):
                idx = str(i + 1)
                buttons_html += f"<button class='quick-reply-btn' data-action='MENU:{topic}:{idx}' style='background: var(--bg-main); border: 1px solid var(--primary); color: var(--primary); padding: 5px 12px; border-radius: 15px; cursor: pointer; font-size: 0.9rem;'>{idx}. {opt}</button>"
            buttons_html += "</div>"
            return jsonify({"response": buttons_html})

    # Check for location keywords
    location_keywords = [
        "location", "live location", "map", "maps", 
        "google map", "google maps", "hospital location"
    ]
    if any(word in msg_lower for word in location_keywords):
        maps_url = "https://www.google.com/maps/search/?api=1&query=ABC+Multi+Speciality+Hospital+Dindigul"
        return jsonify({
            "response": f"You can find ABC Multi-Speciality Hospital on Google Maps here: <a href='{maps_url}' target='_blank' style='color: var(--primary); text-decoration: underline;'>Click here to open map</a>"
        })

    # Sidebar / quick-reply buttons — always answered locally
    if any(w in msg_lower for w in ["appointment", "book appointment", "booking"]):
        return jsonify({
            "response": (
                "You can book an appointment with our doctors:<br><br>"
                "• <b>Dr. Moni</b> — General Medicine (Mon–Fri, 9 AM–1 PM)<br>"
                "• <b>Dr. Karthi</b> — Cardiology (Tue, Thu, Sat, 10 AM–4 PM)<br>"
                "• <b>Dr. Sadha</b> — Neurology (Mon–Fri, 2 PM–6 PM)<br>"
                "• <b>Dr. Priya</b> — Pediatrics (Mon–Sat, 9 AM–12 PM)<br>"
                "• <b>Dr. Sharmila</b> — Dermatology (Tue, Thu, Sat, 11 AM–3 PM)<br>"
                "• <b>Dr. Akshaya</b> — Orthopedics (Mon, Wed, Fri, 10 AM–5 PM)<br><br>"
                "Please visit Reception on the Ground Floor to confirm your slot, "
                "or tell me which doctor/department you prefer."
            )
        })

    if any(w in msg_lower for w in ["specialist", "specialists", "doctor", "doctors"]):
        return jsonify({
            "response": (
                "Available specialists at ABC Multi-Speciality Hospital:<br><br>"
                "• <b>Dr. Moni</b> — General Medicine<br>"
                "• <b>Dr. Karthi</b> — Cardiology<br>"
                "• <b>Dr. Sadha</b> — Neurology<br>"
                "• <b>Dr. Priya</b> — Pediatrics<br>"
                "• <b>Dr. Sharmila</b> — Dermatology<br>"
                "• <b>Dr. Akshaya</b> — Orthopedics<br><br>"
                "Ask about any doctor for their schedule, or say <b>Book Appointment</b> to continue."
            )
        })

    if "ambulance" in msg_lower:
        return jsonify({
            "response": (
                "Ambulance service is available <b>24×7</b>.<br><br>"
                "Call <b>108</b> or contact the Hospital Emergency Desk immediately.<br>"
                "Our Emergency Department is open round the clock."
            )
        })

    if "emergency" in msg_lower:
        return jsonify({
            "response": (
                "For emergencies, call <b>108</b> or visit our Emergency Department "
                "(open <b>24×7</b>).<br><br>"
                "Ambulance is also available 24×7.<br>"
                "If this is life-threatening (heart attack, stroke, severe bleeding, "
                "difficulty breathing), seek emergency care right away."
            )
        })

    conversation = [{"role": "system", "content": SYSTEM_PROMPT}]
    
    for msg in history:
        conversation.append(msg)
        
    conversation.append({"role": "user", "content": user_message})

    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=conversation,
            temperature=0.3,
            max_tokens=300
        )
        answer = response.choices[0].message.content
        return jsonify({"response": answer})
    except Exception as e:
        # If AI is unavailable, still answer common hospital questions
        return jsonify({
            "response": (
                "I can help with hospital information at ABC Multi-Speciality Hospital.<br><br>"
                "Try: <b>Appointments</b>, <b>Specialists</b>, <b>Emergency</b>, "
                "<b>Ambulance</b>, visiting hours, or pharmacy.<br>"
                f"<span style='display:none'>{e}</span>"
            )
        })

if __name__ == '__main__':
    app.run(debug=True, port=5000)