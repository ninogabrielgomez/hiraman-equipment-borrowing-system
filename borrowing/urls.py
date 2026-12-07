from django.urls import path

from . import views

# Namespace so templates can use {% url "borrowing:list" %}
app_name = "borrowing"

urlpatterns = [
    path("", views.borrow_list, name="list"),
    path("add/", views.borrow_create, name="create"),
    path("<int:pk>/edit/", views.borrow_update, name="update"),
    path("<int:pk>/delete/", views.borrow_delete, name="delete"),
]
