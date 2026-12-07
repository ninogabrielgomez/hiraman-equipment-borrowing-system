"""
Adds sample data for testing and demos.

Run with:  python manage.py seed_data

It is safe to run more than once: existing students (same student number),
equipment (same serial number), and borrow records (same student + equipment)
are skipped, so nothing is duplicated.
"""

from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from borrowing.models import BorrowRecord
from borrowing.services import create_borrow, return_borrow
from equipment.models import Equipment
from students.models import Student

# Sample students: (name, student number, program, year level, email)
STUDENTS = [
    ("Juan Dela Cruz", "2023-00101", "BSIT", 2, "juan.delacruz@example.com"),
    ("Maria Santos", "2023-00102", "BSIT", 2, "maria.santos@example.com"),
    ("Jose Reyes", "2022-00215", "BSCS", 3, "jose.reyes@example.com"),
    ("Ana Garcia", "2024-00033", "BSIT", 1, "ana.garcia@example.com"),
    ("Mark Villanueva", "2021-00480", "BSIS", 4, "mark.villanueva@example.com"),
    ("Kristine Bautista", "2022-00307", "BSCS", 3, "kristine.bautista@example.com"),
]

# Sample equipment: (name, serial number, category)
EQUIPMENT = [
    ("Dell Latitude Laptop", "LT-001", "Laptop"),
    ("Lenovo ThinkPad Laptop", "LT-002", "Laptop"),
    ("HP ProBook Laptop", "LT-003", "Laptop"),
    ("Epson Projector", "PJ-001", "Projector"),
    ("BenQ Projector", "PJ-002", "Projector"),
    ("HDMI Cable 3m", "CB-001", "Cable"),
    ("VGA Cable 2m", "CB-002", "Cable"),
    ("JBL Portable Speaker", "AU-001", "Audio"),
    ("Canon DSLR Camera", "CM-001", "Camera"),
    ("Logitech Presenter Remote", "OT-001", "Other"),
]

# Sample borrow records:
# (student number, serial number, days ago borrowed, days until due, days ago returned or None)
# A negative "days until due" means the due date is in the past.
BORROWS = [
    ("2023-00101", "LT-001", 10, -3, None),  # Overdue by 3 days
    ("2023-00102", "PJ-001", 7, -1, None),   # Overdue by 1 day
    ("2022-00215", "CB-001", 2, 5, None),    # Borrowed, due in 5 days
    ("2024-00033", "CM-001", 0, 7, None),    # Borrowed today, due in 7 days
    ("2021-00480", "LT-002", 14, -7, 8),     # Returned (8 days ago)
    ("2022-00307", "AU-001", 5, -2, 3),      # Returned (3 days ago)
]


class Command(BaseCommand):
    help = "Adds sample students, equipment, and borrow records (safe to run twice)."

    # Runs when we type "python manage.py seed_data".
    def handle(self, *args, **options):
        today = timezone.localdate()

        # --- Students ---
        students_added = 0
        for name, number, program, year, email in STUDENTS:
            # get_or_create only creates the student if the number is new.
            _, created = Student.objects.get_or_create(
                student_number=number,
                defaults={
                    "student_name": name,
                    "program": program,
                    "year_level": year,
                    "email": email,
                },
            )
            if created:
                students_added += 1

        # --- Equipment ---
        equipment_added = 0
        for name, serial, category in EQUIPMENT:
            _, created = Equipment.objects.get_or_create(
                serial_number=serial,
                defaults={"name": name, "category": category},
            )
            if created:
                equipment_added += 1

        # --- Borrow records ---
        borrows_added = 0
        for number, serial, days_ago, days_due, returned_days_ago in BORROWS:
            student = Student.objects.get(student_number=number)
            equipment = Equipment.objects.get(serial_number=serial)

            # Skip if this student already has a record for this equipment.
            if BorrowRecord.objects.filter(student=student, equipment=equipment).exists():
                continue

            # Only Available equipment can be borrowed.
            if equipment.status != Equipment.STATUS_AVAILABLE:
                self.stdout.write(self.style.WARNING(
                    f"Skipped borrow of {equipment}: it is already borrowed."
                ))
                continue

            # Use the same service function as the website.
            record = create_borrow(student, equipment, today + timedelta(days=days_due))

            # Move the borrow date into the past (create_borrow uses today).
            record.date_borrowed = today - timedelta(days=days_ago)
            record.save()

            # For returned samples, return the item and set the return date.
            if returned_days_ago is not None:
                return_borrow(record)
                record.date_returned = today - timedelta(days=returned_days_ago)
                record.save()

            borrows_added += 1

        self.stdout.write(self.style.SUCCESS(
            f"Seed data done: {students_added} students, "
            f"{equipment_added} equipment, {borrows_added} borrow records added."
        ))
