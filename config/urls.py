from django.contrib import admin
<<<<<<< HEAD
from django.urls import path , include

urlpatterns = [
    path("admin/", admin.site.urls),
    path('', include('accounts.urls')),
    path("messages/", include("messaging.urls")),
]