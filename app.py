from flask import flash
from flask import Flask, render_template, request, jsonify, redirect, session, flash, url_for
import re
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from flask import Flask, render_template, request, jsonify
from flask import Flask, render_template, request, redirect, session, flash
import re
import joblib
import pandas as pd
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image
import numpy as np
import os

skin_model = load_model("models/skin_model.h5")

skin_classes = [
    "Actinic keratoses",
    "Basal cell carcinoma",
    "Benign keratosis",
    "Dermatofibroma",
    "Melanoma",
    "Nevus",
    "Vascular lesion"
]

disease_model = joblib.load("models/disease_model.pkl")
symptom_columns = joblib.load("models/symptom_columns.pkl")

# Load description & precautions
description_df = pd.read_csv("dataset/symptom_description.csv")
precaution_df = pd.read_csv("dataset/symptom_precaution.csv")



app = Flask(__name__)


app.secret_key = "healthcare_ai_secret_key" 



# =====================================================
# COMPLETE HEALTHCARE + SKIN DISEASE DATABASE
# =====================================================

disease_data = {

    # ---------------- GENERAL ----------------
    "flu": {
        "symptoms": ["fever", "headache", "body pain", "cold", "cough", "fatigue"],
        "advice": "Rest, drink warm fluids, and take fever medicine if needed."
    },

    "common cold": {
        "symptoms": ["sneezing", "runny nose", "cough", "sore throat", "cold"],
        "advice": "Drink warm water and take rest."
    },

    "migraine": {
        "symptoms": ["headache", "nausea", "vomiting", "light sensitivity"],
        "advice": "Rest in a dark quiet room and avoid screens."
    },

    # ---------------- DIGESTIVE ----------------
    "food poisoning": {
        "symptoms": ["loose motion", "diarrhea", "vomiting", "stomach pain", "nausea"],
        "advice": "Drink ORS and stay hydrated."
    },

    "gastritis": {
        "symptoms": ["acidity", "burning stomach", "stomach pain", "bloating"],
        "advice": "Avoid spicy foods and eat light meals."
    },

    # ---------------- PAIN CONDITIONS ----------------
    "muscle strain": {
        "symptoms": ["back pain", "muscle pain", "body pain", "stiffness"],
        "advice": "Rest and apply warm compress."
    },

    "arthritis": {
        "symptoms": ["joint pain", "knee pain", "swelling", "stiff joints"],
        "advice": "Gentle exercise and consult doctor if persistent."
    },

    "kidney stone": {
        "symptoms": ["lower back pain", "side pain", "painful urination"],
        "advice": "Drink plenty of water and consult doctor."
    },

    # ---------------- HEART & ANXIETY ----------------
    "heart problem": {
        "symptoms": ["chest pain", "shortness of breath", "left arm pain", "pressure chest"],
        "advice": "⚠️ Seek medical help immediately."
    },

    "anxiety": {
        "symptoms": ["chest tightness", "fast heartbeat", "fear", "sweating"],
        "advice": "Practice deep breathing and relaxation."
    },

    "hypertension": {
        "symptoms": ["dizziness", "headache", "blurred vision"],
        "advice": "Monitor blood pressure regularly."
    },

    # ---------------- METABOLIC ----------------
    "diabetes": {
        "symptoms": ["frequent urination", "increased thirst", "fatigue", "weight loss"],
        "advice": "Check blood sugar levels and consult doctor."
    },

    # =====================================================
    # SKIN DISEASES
    # =====================================================

    "acne": {
        "symptoms": ["pimples", "acne", "oily skin", "face bumps", "red pimples"],
        "advice": "Wash face twice daily and avoid oily cosmetics."
    },

    "blackheads": {
        "symptoms": ["blackheads", "black spots", "clogged pores"],
        "advice": "Use salicylic acid face wash and gentle exfoliation."
    },

    "whiteheads": {
        "symptoms": ["whiteheads", "white bumps", "closed pores"],
        "advice": "Keep skin clean and avoid heavy creams."
    },

    "fungal infection": {
        "symptoms": ["itching", "red patches", "skin peeling", "circular rash"],
        "advice": "Keep skin dry and apply antifungal cream."
    },

    "eczema": {
        "symptoms": ["dry skin", "itchy skin", "red itchy patches"],
        "advice": "Use moisturizer and avoid harsh soaps."
    },

    "psoriasis": {
        "symptoms": ["scaly skin", "dry flaky skin", "skin redness"],
        "advice": "Consult dermatologist and moisturize regularly."
    },

    "skin allergy": {
        "symptoms": ["skin rash", "itching", "redness", "swelling"],
        "advice": "Avoid allergens and consider antihistamines."
    },

    "ringworm": {
        "symptoms": ["ring shaped rash", "itchy circle rash"],
        "advice": "Apply antifungal cream and keep area dry."
    },

    "sunburn": {
        "symptoms": ["red skin", "burning skin", "peeling skin"],
        "advice": "Apply aloe vera gel and avoid sun exposure."
    },

    "dermatitis": {
        "symptoms": ["skin irritation", "itchy rash", "inflamed skin"],
        "advice": "Use mild soap and soothing lotion."
    },

    "dandruff": {
        "symptoms": ["scalp flakes", "itchy scalp", "white flakes hair"],
        "advice": "Use anti-dandruff shampoo regularly."
    }
}

# =====================================================
# DISEASE DETECTION LOGIC
# =====================================================

def detect_disease(user_input):

    user_input = user_input.lower().replace("-", " ")

    matches = []

    for disease, info in disease_data.items():
        score = 0

        for symptom in info["symptoms"]:
            if symptom.lower() in user_input:
                score += 1

        if score > 0:
            matches.append((disease, score, info["advice"]))

    # No match found
    if not matches:
        return """
⚠️ Unable to clearly identify disease.

Please describe more symptoms like:
• fever
• cough
• stomach pain
• itching
• chest pain
• pimples
"""

    # Sort by best match
    matches.sort(key=lambda x: x[1], reverse=True)

    response = "🩺 Possible Conditions:\n\n"

    for disease, score, advice in matches[:3]:
        response += f"✅ {disease.title()}\nAdvice: {advice}\n\n"

    response += "\n⚠️ Consult a doctor for confirmation."

    return response


# =====================================================
# ROUTES
# =====================================================

@app.route("/")
def home():
    return render_template("home.html")

# @app.route("/")
# def home():
#     return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    user_message = request.json["message"]
    bot_reply = detect_disease(user_message)
    return jsonify({"reply": bot_reply})








import sqlite3

def init_db():
    conn = sqlite3.connect("site.db")
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        phone TEXT,
        email TEXT UNIQUE,
        password TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()




def valid_password(password):

    if len(password) < 8:
        return False

    if not re.search(r"[A-Z]", password):
        return False

    if not re.search(r"[a-z]", password):
        return False

    if not re.search(r"[0-9]", password):
        return False

    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        return False

    return True



@app.route("/register", methods=["GET","POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]
        phone = request.form["phone"]
        email = request.form["email"]
        password = request.form["password"]
        confirm = request.form["confirm"]

        # PHONE VALIDATION
        if not phone.isdigit() or len(phone) != 10:
            flash("Phone number must be 10 digits")
            return redirect("/register")

        # PASSWORD VALIDATION
        pattern = r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&]).{8,}$'
        if not re.match(pattern, password):
            flash("Password not strong enough")
            return redirect("/register")

        if password != confirm:
            flash("Passwords do not match")
            return redirect("/register")

        try:
            conn = sqlite3.connect("site.db")
            cur = conn.cursor()

            cur.execute(
                "INSERT INTO users(username,phone,email,password) VALUES(?,?,?,?)",
                (username,phone,email,password)
            )

            conn.commit()
            conn.close()

            flash("Registration Successful!")
            return redirect("/login")

        except:
            flash("Email already exists")

    return render_template("register.html")


@app.route("/login", methods=["GET","POST"])
def login():

    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        # ================= ADMIN LOGIN =================
        # (Hardcoded admin account)
        if email == "admin@gmail.com" and password == "admin123":
            session["admin"] = "Admin"
            return redirect(url_for("admin_dashboard"))   # change if needed

        # ================= NORMAL USER LOGIN =================
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (email, password)
        )

        user = cursor.fetchone()
        conn.close()

        if user:
            session["user"] = user[1]   # username stored
            return redirect(url_for("home"))
        else:
            flash("Invalid login details")

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect("/login")

    username = session["user"]
    return render_template("dashboard.html", username=username)


# @app.route("/admin_dashboard")
# def admin_dashboard():

#     if "admin" not in session:
#         return redirect(url_for("login"))

#     return render_template("admin_dashboard.html")

@app.route("/admin_dashboard")
def admin_dashboard():

    # protect admin page
    if "admin" not in session:
        return redirect(url_for("login"))

    conn = get_db()
    cursor = conn.cursor()

    # ---- TOTAL USERS COUNT ----
    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]

    # ---- GET ALL USERS ----
    cursor.execute("SELECT id, username, email, phone FROM users")
    users = cursor.fetchall()

    conn.close()

    return render_template(
        "admin_dashboard.html",
        total_users=total_users,
        users=users
    )




@app.route("/delete_user/<int:user_id>")
def delete_user(user_id):

    if "admin" not in session:
        return redirect(url_for("login"))

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM users WHERE id=?", (user_id,))
    conn.commit()
    conn.close()

    return redirect(url_for("admin_dashboard"))





def get_db():
    return sqlite3.connect("site.db")


@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("home"))




@app.route("/index")
def index():

    if "user" not in session:
        session["next_page"] = "index"
        return redirect(url_for("login"))

    return render_template("index.html")



def create_messages_table():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            message TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()

create_messages_table()





def update_messages_table():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            message TEXT,
            status TEXT DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()

update_messages_table()



def update_messages_table():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            message TEXT,
            status TEXT DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()

update_messages_table()



@app.route("/admin_messages")
def admin_messages():

    # allow only admin
    if "admin" not in session:
        return redirect(url_for("login"))

    conn = get_db()
    cursor = conn.cursor()

    # get all messages
    cursor.execute("SELECT * FROM messages ORDER BY id DESC")
    messages = cursor.fetchall()

    conn.close()

    return render_template(
        "admin_messages.html",
        messages=messages
    )


@app.route("/resolve_message/<int:msg_id>")
def resolve_message(msg_id):

    if "admin" not in session:
        return redirect(url_for("login"))

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE messages SET status='Resolved' WHERE id=?",
        (msg_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("admin_messages"))



@app.route("/delete_message/<int:msg_id>")
def delete_message(msg_id):

    if "admin" not in session:
        return redirect(url_for("login"))

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM messages WHERE id=?", (msg_id,))
    conn.commit()
    conn.close()

    return redirect(url_for("admin_messages"))




@app.route("/contact", methods=["POST"])
def contact():

    name = request.form["name"]
    email = request.form["email"]
    message = request.form["message"]

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO messages (name, email, message) VALUES (?, ?, ?)",
        (name, email, message)
    )

    conn.commit()
    conn.close()

    flash("Message sent successfully!")

    return redirect(url_for("home"))



# =====================================================








@app.route("/predict_disease", methods=["POST"])
def predict_disease():

    selected_symptoms = request.form.getlist("symptoms")

    # ---------------- CREATE INPUT VECTOR ----------------
    input_vector = [0] * len(symptom_columns)

    for symptom in selected_symptoms:
        if symptom in symptom_columns:
            index = symptom_columns.index(symptom)
            input_vector[index] = 1

    # ---------------- PREDICT DISEASE ----------------
    disease = disease_model.predict([input_vector])[0]

    # ---------------- CONFIDENCE SCORE ----------------
    probabilities = disease_model.predict_proba([input_vector])
    confidence = round(max(probabilities[0]) * 100, 2)

    # ---------------- GET DESCRIPTION ----------------
    try:
        desc = description_df[
            description_df["Disease"] == disease
        ]["Description"].values[0]
    except:
        desc = "No description available."

    # ---------------- GET PRECAUTIONS ----------------
    try:
        precautions = precaution_df[
            precaution_df["Disease"] == disease
        ].values[0][1:]
    except:
        precautions = ["Consult a doctor for proper medical advice."]

    # ---------- SAVE HISTORY (FIXED POSITION) ----------
    if "user" in session:
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO prediction_history (username, disease, confidence)
            VALUES (?, ?, ?)
        """, (session["user"], disease, confidence))

        conn.commit()
        conn.close()

    # ---------------- RETURN RESULT PAGE ----------------
    return render_template(
        "result.html",
        disease=disease,
        confidence=confidence,
        description=desc,
        precautions=precautions
    )




@app.route("/disease")
def disease():

    if "user" not in session:
        return redirect(url_for("login"))

    return render_template(
        "disease.html",
        symptoms=symptom_columns
    )



def create_history_table():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS prediction_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        disease TEXT,
        confidence REAL,
        date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()


create_history_table()



@app.route("/history")
def history():

    if "user" not in session:
        return redirect(url_for("login"))

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT disease, confidence, date
        FROM prediction_history
        WHERE username=?
        ORDER BY id DESC
    """, (session["user"],))

    records = cursor.fetchall()
    conn.close()

    return render_template("history.html", records=records)




@app.route("/profile")
def profile():

    if "user" not in session:
        return redirect(url_for("login"))

    conn = get_db()
    cursor = conn.cursor()

    username = session["user"]

    # Get user info
    cursor.execute("SELECT username, email, phone FROM users WHERE username=?", (username,))
    user = cursor.fetchone()

    # Total predictions
    cursor.execute("""
        SELECT COUNT(*)
        FROM prediction_history
        WHERE username=?
    """, (username,))
    total_predictions = cursor.fetchone()[0]

    # Last predicted disease
    cursor.execute("""
        SELECT disease, confidence, date
        FROM prediction_history
        WHERE username=?
        ORDER BY id DESC LIMIT 1
    """, (username,))
    last_prediction = cursor.fetchone()

    conn.close()

    return render_template(
        "profile.html",
        user=user,
        total_predictions=total_predictions,
        last_prediction=last_prediction
    )




@app.route("/skin")
def skin():
    return render_template("skin.html")



@app.route("/predict_skin", methods=["POST"])
def predict_skin():

    file = request.files["image"]

    if file.filename == "":
        return "No file selected"

    upload_path = os.path.join("static/uploads", file.filename)
    os.makedirs("static/uploads", exist_ok=True)

    file.save(upload_path)

    # preprocess image
    img = image.load_img(upload_path, target_size=(128,128))
    img_array = image.img_to_array(img)
    img_array = img_array / 255.0
    img_array = np.expand_dims(img_array, axis=0)

    prediction = skin_model.predict(img_array)
    class_index = np.argmax(prediction)

    disease = skin_classes[class_index]
    confidence = round(np.max(prediction) * 100, 2)

    return render_template(
        "skin_result.html",
        disease=disease,
        confidence=confidence,
        img=file.filename
    )




@app.route("/bmi")
def bmi():
    return render_template("calculate_bmi.html")

@app.route("/calculate_bmi", methods=["POST"])
def calculate_bmi():

    height = float(request.form["height"])
    weight = float(request.form["weight"])

    height_m = height / 100
    bmi = weight / (height_m ** 2)

    bmi = round(bmi,2)

    if bmi < 18.5:
        category = "Underweight"
    elif bmi < 25:
        category = "Normal Weight"
    elif bmi < 30:
        category = "Overweight"
    else:
        category = "Obese"

    return render_template("calculate_bmi.html", bmi=bmi, category=category)



# =====================================================
# RUN SERVER
# =====================================================

if __name__ == "__main__":
    app.run(debug=True)