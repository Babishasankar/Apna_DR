import pandas as pd
import os
import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras import layers, models

print("✅ Loading metadata...")

# ---------------- PATHS ----------------
DATA_DIR = "dataset/skin"
IMAGE_DIR = os.path.join(DATA_DIR, "images")
CSV_PATH = os.path.join(DATA_DIR, "HAM10000_metadata.csv")

# ---------------- LOAD CSV ----------------
df = pd.read_csv(CSV_PATH)

# Add image extension
df["image_id"] = df["image_id"] + ".jpg"

# Use diagnosis column as label
df["label"] = df["dx"]

print("Total images found:", len(df))

# ---------------- IMAGE GENERATOR ----------------
datagen = ImageDataGenerator(
    rescale=1./255,
    validation_split=0.2
)

train_generator = datagen.flow_from_dataframe(
    dataframe=df,
    directory=IMAGE_DIR,
    x_col="image_id",
    y_col="label",
    target_size=(128, 128),
    batch_size=32,
    class_mode="categorical",
    subset="training"
)

validation_generator = datagen.flow_from_dataframe(
    dataframe=df,
    directory=IMAGE_DIR,
    x_col="image_id",
    y_col="label",
    target_size=(128, 128),
    batch_size=32,
    class_mode="categorical",
    subset="validation"
)

# ---------------- CNN MODEL ----------------
print("🧠 Building CNN model...")

model = models.Sequential([
    layers.Conv2D(32, (3,3), activation='relu', input_shape=(128,128,3)),
    layers.MaxPooling2D(2,2),

    layers.Conv2D(64, (3,3), activation='relu'),
    layers.MaxPooling2D(2,2),

    layers.Conv2D(128, (3,3), activation='relu'),
    layers.MaxPooling2D(2,2),

    layers.Flatten(),
    layers.Dense(128, activation='relu'),
    layers.Dense(len(train_generator.class_indices), activation='softmax')
])

model.compile(
    optimizer='adam',
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

model.summary()

# ---------------- TRAIN MODEL ----------------
print("🚀 Training started...")

model.fit(
    train_generator,
    validation_data=validation_generator,
    epochs=5
)

# ---------------- SAVE MODEL ----------------
os.makedirs("models", exist_ok=True)

model.save("models/skin_model.h5")

print("✅ Skin disease model trained successfully!")