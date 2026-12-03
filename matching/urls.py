from django.urls import path
from . import views

app_name = "matching"

urlpatterns = [
    path("", views.discover, name="discover"),
    path("profile/", views.edit_profile, name="edit_profile"),
]