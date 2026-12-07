"""
Business logic for borrowing and returning equipment.

These two functions are used by BOTH the page views (borrowing/views.py)
and the JSON API (api/views.py), so the rules live in one place.
"""

from django.utils import timezone

from equipment.models import Equipment

from .models import BorrowRecord


# Saves a new borrow record and marks the equipment as Borrowed.
# Returns the new record.
def create_borrow(student, equipment, due_date):
    record = BorrowRecord.objects.create(
        student=student,
        equipment=equipment,
        due_date=due_date,
    )
    equipment.status = Equipment.STATUS_BORROWED
    equipment.save()
    return record


# Marks a borrow record as Returned (with today's date)
# and makes the equipment Available again. Returns the record.
def return_borrow(record):
    record.date_returned = timezone.localdate()
    record.status = BorrowRecord.STATUS_RETURNED
    record.save()

    record.equipment.status = Equipment.STATUS_AVAILABLE
    record.equipment.save()
    return record
