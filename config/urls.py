"""
Root URL routing for the Equipment Borrowing System.

Each app has its own urls.py. They are connected here with include()
as we build each phase.
"""

from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    # Django's built-in login/logout pages (URL names: "login", "logout").
    path("accounts/", include("django.contrib.auth.urls")),
    # Dashboard (home page).
    path("", include("core.urls")),
    # Students, Equipment, and Borrow Records pages.
    path("students/", include("students.urls")),
    path("equipment/", include("equipment.urls")),
    path("borrows/", include("borrowing.urls")),
    # JSON API endpoints.
    path("api/", include("api.urls")),
]
