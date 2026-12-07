from django.urls import path

from . import views

# Namespace so templates can use {% url "students:list" %}
app_name = "students"

urlpatterns = [
    path("", views.student_list, name="list"),
    path("add/", views.student_create, name="create"),
    path("<int:pk>/edit/", views.student_update, name="update"),
    path("<int:pk>/delete/", views.student_delete, name="delete"),
]
