from django.contrib import admin

from django.contrib import admin
from .models import UserProfile, Meal, FoodItem

admin.site.register(UserProfile)
admin.site.register(Meal)
admin.site.register(FoodItem)
