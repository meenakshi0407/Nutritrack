from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from datetime import date, timedelta,datetime

from .models import UserProfile, Meal, FoodItem
from tracker.ml.model_loader import predict_calories
from django.db import models
from django.http import JsonResponse

def home(request):
    return render(request, "home.html")
# LOGIN
def user_login(request):

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect("dashboard")
        else:
            return render(request, "login.html", {
                "error": "Invalid username or password"
            })

    return render(request, "login.html")


# LOGOUT
def user_logout(request):
    logout(request)
    return redirect("login")


# REGISTER
def register(request):

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        if User.objects.filter(username=username).exists():
            return render(request, "register.html", {
                "error": "User already registered. Please login."
            })

        age = int(request.POST.get("age"))
        gender = request.POST.get("gender")
        weight = float(request.POST.get("weight"))
        height = float(request.POST.get("height"))

        bmi = weight / ((height / 100) ** 2)
        diet_type = request.POST.get("diet_type", "veg")
        calorie_goal = 2000

        user = User.objects.create_user(username=username, password=password)

        UserProfile.objects.create(
            user=user,
            age=age,
            gender=gender,
            weight=weight,
            height=height,
            bmi=bmi,
            calorie_goal=calorie_goal,
            diet_type=diet_type
        )

        return redirect("login")

    return render(request, "register.html")


@login_required
def dashboard(request):

    profile, created = UserProfile.objects.get_or_create(
        user=request.user,
        defaults={
            "age": 0,
            "gender": "unknown",
            "weight": 0,
            "height": 0,
            "bmi": 0,
            "calorie_goal": 2000
        }
    )

    # Get selected date from calendar
    selected_date = request.GET.get("date")

    if selected_date:
        selected_date = datetime.strptime(selected_date, "%Y-%m-%d").date()
    else:
        selected_date = date.today()

    # Get meals for selected date
    meals = Meal.objects.filter(user=request.user, date=selected_date)

    total_calories = 0
    total_carbs = 0
    total_protein = 0
    total_fat = 0
    total_fiber = 0

    for meal in meals:
        total_calories += meal.calories

        if meal.food:
            food = meal.food
            qty = meal.quantity

            total_carbs += (food.carbs * qty) / 100
            total_protein += (food.protein * qty) / 100
            total_fat += (food.fat * qty) / 100
            total_fiber += (food.fiber * qty) / 100

    # WEEKLY DATA (for chart)
    week_days = []
    week_calories = []

    for i in range(6, -1, -1):
        day = date.today() - timedelta(days=i)
        day_meals = Meal.objects.filter(user=request.user, date=day)

        total_day_calories = sum(m.calories for m in day_meals)

        week_days.append(day.strftime("%a"))
        week_calories.append(round(total_day_calories, 2))

    # ML Prediction
    if meals.exists():
        predicted_calories = predict_calories(
            total_carbs,
            total_protein,
            total_fat,
            total_fiber
        )
    else:
        predicted_calories = 0

    goal = profile.calorie_goal if profile.calorie_goal else 2000

    percent = 0
    if goal > 0:
        percent = round((total_calories / goal) * 100, 2)

    calorie_diff = total_calories - goal
    # AI INSIGHT
    insight = ""
    if total_calories == 0:
        insight = "No meals logged for this day."

    elif total_calories > goal:
        extra = round(total_calories - goal, 2)
        insight = f"You exceeded your goal by {extra} kcal."

    elif total_calories < goal * 0.5:
        insight = "You're far below your goal. Add a proper meal."

    elif total_calories < goal:
        remaining = round(goal - total_calories, 2)
        insight = f"You need {remaining} kcal to reach your goal."

    else:
        insight = "You're doing well. Keep maintaining balance!"

    remaining_calories = max(goal - total_calories, 0)
    extra_calories = max(total_calories - goal, 0)
    display_calories = total_calories

   
    # ✅ NEW SMART SUGGESTION ENGINE
    suggestions = generate_meal_suggestions(
        profile,
        total_calories,
        total_protein,
        goal,
        meals
    )
    water_intake = request.session.get("water_intake", 0)
    water_goal = 3000  # ml

    water_percent = (water_intake / water_goal) * 100 if water_goal > 0 else 0
    # Meal counts
    breakfast_count = meals.filter(meal_type="breakfast").count()
    lunch_count = meals.filter(meal_type="lunch").count()
    snack_count = meals.filter(meal_type="snack").count()
    dinner_count = meals.filter(meal_type="dinner").count()

    breakfast_cal = sum(m.calories for m in meals.filter(meal_type="breakfast"))
    lunch_cal = sum(m.calories for m in meals.filter(meal_type="lunch"))
    snack_cal = sum(m.calories for m in meals.filter(meal_type="snack"))
    dinner_cal = sum(m.calories for m in meals.filter(meal_type="dinner"))

    breakfast_meals = meals.filter(meal_type="breakfast")
    lunch_meals = meals.filter(meal_type="lunch")
    snack_meals = meals.filter(meal_type="snack")
    dinner_meals = meals.filter(meal_type="dinner")

    current_hour = datetime.now().hour

    meal_reminder = ""

    # MORNING

    if current_hour < 11:

        if not meals.filter(
            meal_type="breakfast"
        ).exists():

            meal_reminder = (
                "⚠️ Breakfast not logged today."
            )

    # AFTERNOON

    elif current_hour < 16:

        if not meals.filter(
            meal_type="lunch"
        ).exists():

            meal_reminder = (
                "⚠️ Lunch not logged today."
            )

    # EVENING

    else:

        if not meals.filter(
            meal_type="dinner"
        ).exists():

            meal_reminder = (
                "⚠️ Dinner not logged today."
            )

    # ALL MEALS LOGGED

    if meal_reminder == "":

        meal_reminder = (
            "✅ Great job! Stay healthy."
        )
    
    context = {
    "selected_date": selected_date,
    "profile": profile,
    "meals": meals,

    "meals_json": list(meals.values(
            "meal_type",
            "quantity",
            "food__name"
        )),  

    "total": round(total_calories, 2),
    "goal": goal,
    "percent": percent,
    "predicted_calories": round(predicted_calories, 2),
    "carbs": round(total_carbs, 2),
    "protein": round(total_protein, 2),
    "fat": round(total_fat, 2),
    "breakfast_count": breakfast_count,
    "lunch_count": lunch_count,
    "snack_count": snack_count,
    "dinner_count": dinner_count,

    "week_days": week_days,
    "week_calories": week_calories,
    "insight": insight,
    "suggestions": suggestions,
    "breakfast_cal": round(breakfast_cal, 2),
    "lunch_cal": round(lunch_cal, 2),
    "snack_cal": round(snack_cal, 2),
    "dinner_cal": round(dinner_cal, 2),

    "breakfast_meals": breakfast_meals,
    "lunch_meals": lunch_meals,
    "snack_meals": snack_meals,
    "dinner_meals": dinner_meals,

    "total_protein": round(total_protein, 2),
    "total_calories": round(total_calories, 2),

    "calorie_diff": round(calorie_diff, 2),
    "remaining_calories": round(remaining_calories, 2),
    "extra_calories": round(extra_calories, 2),
    "display_calories": round(display_calories, 2),

    "water_intake": water_intake,
    "water_goal": water_goal,
    "water_percent": min(water_percent, 100),
    "meal_reminder": meal_reminder
    }

    return render(request, "dashboard.html", context)

@login_required
def meal_detail(request, meal_type):

    meals = Meal.objects.filter(
        user=request.user,
        meal_type=meal_type
    ).order_by('-date')

    return render(request, "meal_detail.html", {
        "meals": meals,
        "meal_type": meal_type
    })

def generate_meal_suggestions(profile, total_calories, total_protein, goal, meals):
    suggestions = []

    # 🔍 Get user's frequent foods (history-based)
    frequent_foods = (
        meals.values("food__name")
        .annotate(count=models.Count("food__name"))
        .order_by("-count")[:3]
    )

    # 🧠 CONDITION 1: Exceeded calories
    if total_calories > goal:
        suggestions = [
            {"name": "Cucumber Salad", "cal": 50},
            {"name": "Green Tea", "cal": 5},
            {"name": "Fruit Bowl", "cal": 80},
        ]

    # 🧠 CONDITION 2: Low protein
    elif total_protein < 50:
        if profile.diet_type == "veg":
            suggestions = [
                {"name": "Paneer Bhurji", "cal": 200},
                {"name": "Dal Tadka", "cal": 180},
            ]
        else:
            suggestions = [
                {"name": "Boiled Eggs", "cal": 155},
                {"name": "Grilled Chicken", "cal": 250},
            ]

    # 🧠 CONDITION 3: Low calories
    elif total_calories < goal * 0.5:
        suggestions = [
            {"name": "Rice + Dal", "cal": 250},
            {"name": "Chapati + Sabzi", "cal": 200},
        ]

    # 🧠 CONDITION 4: Smart history-based suggestion
    elif frequent_foods:
        suggestions = [
            {
                "name": f"{food['food__name']} (Your Favorite)",
                "cal": "Repeat Meal"
            }
            for food in frequent_foods
        ]

    # 🧠 DEFAULT
    else:
        suggestions = [
            {"name": "Balanced Meal", "cal": 300},
            {"name": "Protein Shake", "cal": 180},
        ]

    return suggestions


from django.contrib.auth.decorators import login_required
from django.http import JsonResponse

@login_required
def add_water(request):
    amount = int(request.GET.get("amount", 0))

    current = request.session.get("water_intake", 0)
    request.session["water_intake"] = current + amount

    request.session.modified = True

    return JsonResponse({
        "status": "ok",
        "new_total": request.session["water_intake"]  # ✅ helpful for debug
    })
# ADD MEAL
@login_required
def add_meal(request):

    meal_type = request.GET.get("meal")
    foods = FoodItem.objects.all()

    if request.method == "POST":

        food_name = request.POST.get("food_name", "").strip()
        quantity = request.POST.get("quantity", 0)

        try:
            quantity = float(quantity)
        except:
            quantity = 0

        food = FoodItem.objects.filter(name__iexact=food_name).first()

        if not food:
            return render(request, "add_meal.html", {
                "foods": foods,
                "meal": meal_type,
                "error": "Food not found in database"
            })

        calories = (food.calories * quantity) / 100

        Meal.objects.create(
            user=request.user,
            meal_type=meal_type,
            food=food,
            quantity=quantity,
            calories=calories
        )

        return redirect("dashboard")

    return render(request, "add_meal.html", {
        "foods": foods,
        "meal": meal_type
    })

from tensorflow.keras.preprocessing import image
import numpy as np
from .ml.cnn_predictor import predict_food


@login_required
def scan_food(request):

    predicted_food = None

    calories = None

    meal_type = request.GET.get("meal")

    if request.method == "POST":

        step = request.POST.get("step")

        meal_type = request.POST.get("meal_type")

        # STEP 1 → CNN Prediction

        if step == "predict":

            image_file = request.FILES.get(
                "food_image"
            )

            if image_file:

                predicted_food = predict_food(
                    image_file
                )

                food = FoodItem.objects.filter(
                    name__icontains=predicted_food
                ).first()

                if food:

                    calories = food.calories

        # STEP 2 → Save Meal

        elif step == "save":

            food_name = request.POST.get(
                "food_name"
            )

            quantity = float(
                request.POST.get("quantity")
            )

            food = FoodItem.objects.filter(
                name__icontains=food_name
            ).first()

            if food:

                total_calories = (
                    food.calories * quantity
                ) / 100

                Meal.objects.create(

                    user=request.user,

                    meal_type=meal_type,

                    food=food,

                    quantity=quantity,

                    calories=total_calories

                )

                return redirect("dashboard")

    return render(request, "scan_food.html", {

        "predicted_food": predicted_food,

        "calories": calories,

        "meal_type": meal_type

    })