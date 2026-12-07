from django.db import models
from django.utils import timezone

from equipment.models import Equipment
from students.models import Student


# A BorrowRecord stores which student borrowed which equipment,
# when it was borrowed, when it is due, and when it was returned.
class BorrowRecord(models.Model):
    STATUS_BORROWED = "Borrowed"
    STATUS_RETURNED = "Returned"
    STATUS_CHOICES = [
        (STATUS_BORROWED, "Borrowed"),
        (STATUS_RETURNED, "Returned"),
    ]

    # PROTECT stops a Student or Equipment from being deleted
    # while it still has borrow records.
    student = models.ForeignKey(
        Student, on_delete=models.PROTECT, related_name="borrow_records"
    )
    equipment = models.ForeignKey(
        Equipment, on_delete=models.PROTECT, related_name="borrow_records"
    )
    date_borrowed = models.DateField(default=timezone.localdate)
    due_date = models.DateField()
    date_returned = models.DateField(null=True, blank=True)
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default=STATUS_BORROWED
    )

    class Meta:
        # Newest records first.
        ordering = ["-date_borrowed", "-id"]

    # Shows the record as "student - equipment".
    def __str__(self):
        return f"{self.student} - {self.equipment}"

    # True when the item is still borrowed and the due date has already passed.
    # This is computed every time; it is NOT saved in the database.
    @property
    def is_overdue(self):
        return (
            self.status == self.STATUS_BORROWED
            and self.due_date < timezone.localdate()
        )

    # The status to show on screen: "Overdue", "Borrowed", or "Returned".
    @property
    def display_status(self):
        if self.is_overdue:
            return "Overdue"
        return self.status
