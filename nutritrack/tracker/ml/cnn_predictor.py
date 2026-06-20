import numpy as np
import pickle
import os
import tensorflow as tf

from io import BytesIO

tf.config.threading.set_intra_op_parallelism_threads(2)
tf.config.threading.set_inter_op_parallelism_threads(1)

from django.conf import settings
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image

MODEL_PATH = os.path.join(settings.BASE_DIR, "tracker", "ml", "IndianFoodClassifier.keras")
LABEL_PATH = os.path.join(settings.BASE_DIR, "tracker", "ml", "class_indices.pkl")  # ← confirmed filename

# ── Load model once ───────────────────────────────────────────────
model = load_model(MODEL_PATH)

# ── Load class_indices.pkl ────────────────────────────────────────
with open(LABEL_PATH, "rb") as f:
    raw_labels = pickle.load(f)

# Debug: show what the pkl actually contains
print(f"[CNN] pkl type: {type(raw_labels)}")
print(f"[CNN] pkl sample (first 3): {dict(list(raw_labels.items())[:3])}")
# Expected output:
# pkl type: <class 'dict'>
# pkl sample: {'adhirasam': 0, 'aloo_gobi': 1, 'aloo_matar': 2}

# Keras saves as {class_name: index} → invert to {index: class_name}
if isinstance(next(iter(raw_labels)), str):
    # Keys are strings (class names) → invert
    class_labels = {v: k for k, v in raw_labels.items()}
    print(f"[CNN] Inverted labels. Sample: {dict(list(class_labels.items())[:3])}")
else:
    # Keys are already ints (index → name) → use as-is
    class_labels = raw_labels
    print(f"[CNN] Labels already index→name. Sample: {dict(list(class_labels.items())[:3])}")

print("[CNN] FUNCTION CALLED")
def predict_food(img_file):
    try:
        # Preprocess image
        img = image.load_img(BytesIO(img_file.read()), target_size=(224, 224))
        img_array = image.img_to_array(img)
        img_array = np.expand_dims(img_array, axis=0) / 255.0

        # Prediction
        preds = model.predict(img_array, verbose=0)
        class_idx = int(np.argmax(preds[0]))
        confidence = float(preds[0][class_idx])

        print(f"[CNN] class_idx: {class_idx} | confidence: {confidence:.2%}")

        if confidence < 0.1:
            return None

        raw_name = class_labels.get(class_idx)

        if not raw_name:
            return None

        cleaned_name = raw_name.replace("_", " ").title()

        print(f"[CNN] Final predicted name: '{cleaned_name}'")

        return cleaned_name

    except Exception as e:
        print(f"[CNN] Prediction error: {e}")
        return None