from django.contrib import admin

from django.urls import path , include

urlpatterns = [
    path("admin/", admin.site.urls),
    path('', include('accounts.urls')),
    path("messages/", include("messaging.urls")),
    path("matching/", include("matching.urls")),
]