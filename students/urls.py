from django.urls import path

from . import views

# Namespace so templates can use {% url "students:name" %}
app_name = "students"

# Student pages are added here in a later phase.
urlpatterns = []
