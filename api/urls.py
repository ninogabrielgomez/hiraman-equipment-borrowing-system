from django.urls import path

from . import views

# Namespace so templates can use {% url "api:name" %}
app_name = "api"

# JSON API endpoints are added here in a later phase.
urlpatterns = []
