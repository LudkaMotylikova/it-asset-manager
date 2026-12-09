from django.contrib import admin  # module for the admin site
from django.urls import path, include # module for URL routing and including other URL configurations

urlpatterns = [                         # list of URL patterns for the project
    path("admin/", admin.site.urls),
    path("", include("inventory.urls")),    # inventory.urls -> inventory/urls.py
]
