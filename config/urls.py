"""
Root URL routing for the Equipment Borrowing System.

Each app has its own urls.py. They are connected here with include()
as we build each phase.
"""

from django.contrib import admin
from django.urls import path

urlpatterns = [
    path("admin/", admin.site.urls),
]
