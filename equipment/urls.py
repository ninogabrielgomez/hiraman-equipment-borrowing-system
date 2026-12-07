from django.urls import path

from . import views

# Namespace so templates can use {% url "equipment:list" %}
app_name = "equipment"

urlpatterns = [
    path("", views.equipment_list, name="list"),
    path("add/", views.equipment_create, name="create"),
    path("<int:pk>/edit/", views.equipment_update, name="update"),
    path("<int:pk>/delete/", views.equipment_delete, name="delete"),
]
