from django.urls import path

from . import views

# Namespace so templates can use {% url "core:name" %}
app_name = "core"

# Dashboard pages are added here in a later phase.
urlpatterns = []
