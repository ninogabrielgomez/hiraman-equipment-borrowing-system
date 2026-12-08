"""
Adds sample data for testing and demos.

Run with:  python manage.py seed_data

It is safe to run more than once: existing students (same student number),
equipment (same serial number), and borrow records (same student + equipment)
are skipped, so nothing is duplicated.

Run with:  python manage.py seed_data --reset
to first DELETE every borrow record and every equipment item, then add the
sample data again. Use it to replace old demo data (for example the old IT
equipment) with the laboratory equipment below. Students are kept.
"""

from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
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

# Sample laboratory equipment: (name, serial number, category)
# Serial prefixes: GL = Glassware, MT = Measuring tools,
# HE = Heating equipment, HS = Holding and support tools.
EQUIPMENT = [
    # Glassware (containers)
    ("Beaker", "GL-001", "Glassware"),
    ("Test tube", "GL-002", "Glassware"),
    ("Flask (Erlenmeyer flask)", "GL-003", "Glassware"),
    ("Watch glass", "GL-004", "Glassware"),
    # Measuring tools
    ("Graduated cylinder", "MT-001", "Measuring tools"),
    ("Thermometer", "MT-002", "Measuring tools"),
    ("Weighing scale (balance)", "MT-003", "Measuring tools"),
    ("Dropper", "MT-004", "Measuring tools"),
    # Heating equipment
    ("Bunsen burner", "HE-001", "Heating equipment"),
    ("Alcohol lamp", "HE-002", "Heating equipment"),
    ("Tripod stand", "HE-003", "Heating equipment"),
    ("Wire gauze", "HE-004", "Heating equipment"),
    # Holding and support tools
    ("Test tube holder", "HS-001", "Holding and support tools"),
    ("Test tube rack", "HS-002", "Holding and support tools"),
    ("Crucible tongs", "HS-003", "Holding and support tools"),
    ("Clamp (with iron stand)", "HS-004", "Holding and support tools"),
]

# Sample borrow records:
# (student number, serial number, days ago borrowed, days until due, days ago returned or None)
# A negative "days until due" means the due date is in the past.
# Watch glass (GL-004) is left Available on purpose: the Selenium test borrows it.
BORROWS = [
    ("2023-00101", "GL-001", 10, -3, None),  # Beaker: overdue by 3 days
    ("2023-00102", "HE-001", 7, -1, None),   # Bunsen burner: overdue by 1 day
    ("2022-00215", "MT-001", 2, 5, None),    # Graduated cylinder: borrowed, due in 5 days
    ("2024-00033", "MT-003", 0, 7, None),    # Weighing scale: borrowed today, due in 7 days
    ("2021-00480", "HS-002", 14, -7, 8),     # Test tube rack: returned (8 days ago)
    ("2022-00307", "GL-003", 5, -2, 3),      # Erlenmeyer flask: returned (3 days ago)
]


class Command(BaseCommand):
    help = "Adds sample students, laboratory equipment, and borrow records (safe to run twice)."

    # Adds the optional --reset flag.
    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Delete ALL borrow records and ALL equipment first, then add the sample data. Students are kept.",
        )

    # Runs when we type "python manage.py seed_data".
    @transaction.atomic
    def handle(self, *args, **options):
        today = timezone.localdate()

        # --- Optional reset ---
        # Borrow records are deleted first, because equipment with borrow
        # records cannot be deleted (on_delete=PROTECT).
        if options["reset"]:
            borrows_deleted, _ = BorrowRecord.objects.all().delete()
            equipment_deleted, _ = Equipment.objects.all().delete()
            self.stdout.write(self.style.WARNING(
                f"Reset: deleted {borrows_deleted} borrow records and {equipment_deleted} equipment."
            ))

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
