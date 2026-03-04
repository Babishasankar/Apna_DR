import pandas as pd

df = pd.read_csv("diseases.csv")

df["symptoms"] = df["symptoms"].apply(
    lambda x: [s.strip().lower() for s in x.split(",")]
)

alias = {
    "loose motion": "diarrhea",
    "body ache": "body pain",
}

emergency_keywords = [
    "chest pain",
    "breathing problem",
]

def detect_diseases(user_text):

    text = user_text.lower()

    for k, v in alias.items():
        if k in text:
            text += " " + v

    matches = []

    for _, row in df.iterrows():
        score = 0

        for symptom in row["symptoms"]:
            if symptom in text:
                score += 1

        if score > 0:
            confidence = int((score / len(row["symptoms"])) * 100)
            matches.append((row, confidence))

    matches.sort(key=lambda x: x[1], reverse=True)
    return matches[:3]


def healthcare_response(message):

    text = message.lower()

    for word in emergency_keywords:
        if word in text:
            return "🚨 Emergency detected. Visit hospital immediately."

    results = detect_diseases(message)

    if not results:
        return "Please describe more symptoms."

    reply = ""

    for row, confidence in results:
        reply += f"""
Disease: {row['disease']}
Confidence: {confidence}%

About:
{row['about']}

Care:
{row['care']}

------------------
"""

    return reply