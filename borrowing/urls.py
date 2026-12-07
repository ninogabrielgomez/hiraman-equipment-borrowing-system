from django.urls import path

from . import views

# Namespace so templates can use {% url "borrowing:name" %}
app_name = "borrowing"

# Borrow record pages are added here in a later phase.
urlpatterns = []
