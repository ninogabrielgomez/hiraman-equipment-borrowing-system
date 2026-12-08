from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import render
from django.utils import timezone

from borrowing.models import BorrowRecord
from equipment.models import Equipment
from students.models import Student


# Shows the dashboard (home page) with summary data from the database.
# Only logged-in staff can see it.
@login_required
def dashboard(request):
    today = timezone.localdate()

    # Overdue = still Borrowed and the due date has already passed.
    overdue_records = BorrowRecord.objects.select_related("student", "equipment").filter(
        status=BorrowRecord.STATUS_BORROWED, due_date__lt=today
    ).order_by("due_date")

    # Add "days_overdue" to each overdue record so the template can show it.
    for record in overdue_records:
        record.days_overdue = (today - record.due_date).days

    # The 5 newest borrow records (the model already orders newest first).
    recent_records = BorrowRecord.objects.select_related("student", "equipment")[:5]

    # Total and available equipment in each category, counted in the database:
    # {"Glassware": {"total": 4, "available": 3}, ...}
    counts = {
        row["category"]: row
        for row in Equipment.objects.values("category").annotate(
            total=Count("id"),
            available=Count("id", filter=Q(status=Equipment.STATUS_AVAILABLE)),
        )
    }

    # One row per category, in the same order as the category dropdown,
    # including categories that have no equipment yet.
    # "percent" is the share of items that are Available (for the small bar).
    category_counts = []
    for value, label in Equipment.CATEGORY_CHOICES:
        row = counts.get(value, {"total": 0, "available": 0})
        percent = round(row["available"] * 100 / row["total"]) if row["total"] else 0
        category_counts.append({
            "category": value,
            "label": label,
            "total": row["total"],
            "available": row["available"],
            "percent": percent,
        })

    context = {
        "total_equipment": Equipment.objects.count(),
        "available_count": Equipment.objects.filter(status=Equipment.STATUS_AVAILABLE).count(),
        "borrowed_count": Equipment.objects.filter(status=Equipment.STATUS_BORROWED).count(),
        "overdue_count": len(overdue_records),
        "total_students": Student.objects.count(),
        "overdue_records": overdue_records,
        "recent_records": recent_records,
        "category_counts": category_counts,
    }
    return render(request, "dashboard/index.html", context)
