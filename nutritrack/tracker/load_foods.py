import pandas as pd
from tracker.models import FoodItem

df = pd.read_csv("Indian_Food_Nutrition_Processed.csv")

df = df.rename(columns={
    "Dish Name": "name",
    "Calories (kcal)": "calories",
    "Carbohydrates (g)": "carbs",
    "Protein (g)": "protein",
    "Fats (g)": "fat",
    "Fibre (g)": "fiber"
})

for _, row in df.iterrows():
    FoodItem.objects.create(
        name=row["name"],
        calories=row["calories"],
        carbs=row["carbs"],
        protein=row["protein"],
        fat=row["fat"],
        fiber=row["fiber"]
    )

print("Foods imported successfully!")