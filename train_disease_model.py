import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import joblib
import os

print("Loading dataset...")

# Load dataset
df = pd.read_csv("dataset/dataset.csv")

# Target (disease)
y = df["Disease"]

# Symptom columns
symptom_cols = df.columns[1:]

# Collect all unique symptoms
all_symptoms = set()

for col in symptom_cols:
    all_symptoms.update(df[col].dropna().astype(str).str.strip())

all_symptoms = sorted(all_symptoms)

print("Total symptoms found:", len(all_symptoms))

# Create binary symptom matrix
X = pd.DataFrame(0, index=df.index, columns=all_symptoms)

for i, row in df.iterrows():
    for col in symptom_cols:
        symptom = row[col]
        if pd.notna(symptom):
            X.at[i, str(symptom).strip()] = 1

# Train ML model
model = RandomForestClassifier()
model.fit(X, y)

# Ensure models folder exists
os.makedirs("models", exist_ok=True)

# Save trained model
joblib.dump(model, "models/disease_model.pkl")
joblib.dump(list(X.columns), "models/symptom_columns.pkl")

print("✅ Model trained successfully!")