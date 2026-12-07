from django.contrib import admin

from .models import BorrowRecord


# Shows borrow records in the Django admin with columns, search, and filters.
@admin.register(BorrowRecord)
class BorrowRecordAdmin(admin.ModelAdmin):
    list_display = (
        "student",
        "equipment",
        "date_borrowed",
        "due_date",
        "date_returned",
        "status",
        "is_overdue",
    )
    search_fields = ("student__student_name", "equipment__name", "equipment__serial_number")
    list_filter = ("status", "date_borrowed", "due_date")
