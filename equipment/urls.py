from django.urls import path

from . import views

# Namespace so templates can use {% url "equipment:name" %}
app_name = "equipment"

# Equipment pages are added here in a later phase.
urlpatterns = []
