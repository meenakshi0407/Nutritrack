from django.urls import path
from . import views

urlpatterns = [

    #  path("", views.register, name="register"),
    path("", views.user_login, name="login"),
    path("login/", views.user_login, name="login"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("add_meal/", views.add_meal, name="add_meal"),
    path("logout/", views.user_logout, name="logout"),
    

]