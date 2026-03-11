from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from datetime import date

from .models import UserProfile, Meal, FoodItem
from tracker.ml.model_loader import predict_calories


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
        calorie_goal = 2000

        user = User.objects.create_user(username=username, password=password)

        UserProfile.objects.create(
            user=user,
            age=age,
            gender=gender,
            weight=weight,
            height=height,
            bmi=bmi,
            calorie_goal=calorie_goal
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

    if not selected_date:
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
        percent = round((predicted_calories / goal) * 100, 2)

    # Meal counts
    breakfast_count = meals.filter(meal_type="breakfast").count()
    lunch_count = meals.filter(meal_type="lunch").count()
    snack_count = meals.filter(meal_type="snack").count()
    dinner_count = meals.filter(meal_type="dinner").count()

    context = {
        "selected_date": selected_date,
        "profile": profile,
        "meals": meals,
        "total": total_calories,
        "goal": goal,
        "percent": percent,
        "predicted_calories": round(predicted_calories, 2),
        "carbs": round(total_carbs, 2),
        "protein": round(total_protein, 2),
        "fat": round(total_fat, 2),
        "breakfast_count": breakfast_count,
        "lunch_count": lunch_count,
        "snack_count": snack_count,
        "dinner_count": dinner_count
    }

    return render(request, "dashboard.html", context)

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