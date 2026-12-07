from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


# A Student is a borrower record. Students do not log in;
# lab staff create and manage these records.
class Student(models.Model):
    student_name = models.CharField(max_length=100)
    student_number = models.CharField(max_length=20, unique=True)
    program = models.CharField(max_length=100)
    # Year level must be from 1 to 4.
    year_level = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(4)]
    )
    email = models.EmailField()

    class Meta:
        ordering = ["student_name"]

    # Shows the student's name in dropdowns and in the admin.
    def __str__(self):
        return self.student_name
