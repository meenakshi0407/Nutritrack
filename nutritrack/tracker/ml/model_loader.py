import joblib
import numpy as np

# Load model only once
model = joblib.load("tracker/ml/calorie_model.pkl")

def predict_calories(carbs, protein, fat, fiber):

    X = np.array([[carbs, protein, fat, fiber]])

    prediction = model.predict(X)

    return float(prediction[0])