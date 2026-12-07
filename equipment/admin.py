from django.contrib import admin

from .models import Equipment


# Shows equipment in the Django admin with columns, search, and filters.
@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
    list_display = ("name", "serial_number", "category", "status", "created_at")
    search_fields = ("name", "serial_number")
    list_filter = ("category", "status")
