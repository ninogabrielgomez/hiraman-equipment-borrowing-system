from django.contrib import admin

from .models import Student


# Shows students in the Django admin with columns, search, and filters.
@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("student_name", "student_number", "program", "year_level", "email")
    search_fields = ("student_name", "student_number", "email")
    list_filter = ("program", "year_level")
