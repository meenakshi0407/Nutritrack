from django.db import models
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect


class UserProfile(models.Model):

    user = models.OneToOneField(User, on_delete=models.CASCADE)

    age = models.IntegerField()

    gender = models.CharField(max_length=10)

    weight = models.FloatField()

    height = models.FloatField()

    bmi = models.FloatField()

    calorie_goal = models.IntegerField()

    diet_type = models.CharField(
        max_length=10,
        choices=[
            ("veg", "Vegetarian"),
            ("nonveg", "Non-Vegetarian")
        ],
        default="veg"
    )

    def __str__(self):
        return self.user.username


class FoodItem(models.Model):

    name = models.CharField(max_length=200)

    calories = models.FloatField()

    protein = models.FloatField(default=0)

    carbs = models.FloatField(default=0)

    fat = models.FloatField(default=0)

    fiber = models.FloatField(default=0)

    category = models.CharField(max_length=100, null=True, blank=True)

    def __str__(self):
        return self.name

class Meal(models.Model):

    MEAL_CHOICES = [
        ('breakfast','Breakfast'),
        ('lunch','Lunch'),
        ('dinner','Dinner'),
        ('snack','Snack'),
    ]

    user = models.ForeignKey(User,on_delete=models.CASCADE)

    meal_type = models.CharField(max_length=20,choices=MEAL_CHOICES)

    food = models.ForeignKey(FoodItem,on_delete=models.CASCADE)

    quantity = models.FloatField(default=100)  # in grams

    calories = models.FloatField()

    date = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.meal_type}"