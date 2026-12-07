from django.db import models


# An Equipment item is something in the laboratory that can be borrowed.
class Equipment(models.Model):
    # Choices for the category dropdown.
    CATEGORY_CHOICES = [
        ("Laptop", "Laptop"),
        ("Projector", "Projector"),
        ("Cable", "Cable"),
        ("Audio", "Audio"),
        ("Camera", "Camera"),
        ("Other", "Other"),
    ]

    # Choices for the status. New equipment starts as Available.
    STATUS_AVAILABLE = "Available"
    STATUS_BORROWED = "Borrowed"
    STATUS_CHOICES = [
        (STATUS_AVAILABLE, "Available"),
        (STATUS_BORROWED, "Borrowed"),
    ]

    name = models.CharField(max_length=100)
    serial_number = models.CharField(max_length=50, unique=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default=STATUS_AVAILABLE
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "equipment"

    # Shows the equipment as "name (serial)", e.g. "Dell Laptop (LT-001)".
    def __str__(self):
        return f"{self.name} ({self.serial_number})"
