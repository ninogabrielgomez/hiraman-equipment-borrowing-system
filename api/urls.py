from django.urls import path

from . import views

# Namespace so templates can use {% url "api:equipment_list" %}
app_name = "api"

urlpatterns = [
    path("equipment/", views.api_equipment_list, name="equipment_list"),
    path("borrows/", views.api_borrow_list, name="borrow_list"),
    path("borrows/<int:pk>/return/", views.api_borrow_return, name="borrow_return"),
]
