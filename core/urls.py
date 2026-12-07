from django.urls import path

from . import views

# Namespace so templates can use {% url "core:dashboard" %}
app_name = "core"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
]
