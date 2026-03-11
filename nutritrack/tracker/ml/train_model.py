import pandas as pd
import os
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
import joblib

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

data_path = os.path.join(BASE_DIR, "Indian_Food_Nutrition_Processed.csv")

# Load dataset
df = pd.read_csv(data_path)

# Rename columns
df = df.rename(columns={
    "Calories (kcal)": "calories",
    "Carbohydrates (g)": "carbs",
    "Protein (g)": "protein",
    "Fats (g)": "fat",
    "Fibre (g)": "fiber"
})

X = df[["carbs", "protein", "fat", "fiber"]]
y = df["calories"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

model = RandomForestRegressor(
    n_estimators=200,
    random_state=42
)

model.fit(X_train, y_train)

model_path = os.path.join(BASE_DIR, "calorie_model.pkl")
joblib.dump(model, model_path)

print("Model trained and saved!")