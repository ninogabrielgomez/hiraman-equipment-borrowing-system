"""
JSON API for the Equipment Borrowing System.

Every view starts with the same two checks:
  1. Is the user logged in?      If not -> 401
  2. Is the HTTP method allowed? If not -> 405
The JSON dictionaries are built directly inside each view.
"""

import json

from django.http import JsonResponse

from borrowing.forms import BorrowRecordForm
from borrowing.models import BorrowRecord
from borrowing.services import create_borrow, return_borrow
from equipment.models import Equipment


# GET /api/equipment/
# Returns all equipment as JSON: {"count": N, "results": [...]}
def api_equipment_list(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Authentication required."}, status=401)
    if request.method != "GET":
        return JsonResponse({"error": "Method not allowed."}, status=405)

    results = []
    for item in Equipment.objects.all():
        results.append({
            "id": item.id,
            "name": item.name,
            "serial_number": item.serial_number,
            "category": item.category,
            "status": item.status,
        })
    return JsonResponse({"count": len(results), "results": results}, status=200)


# GET  /api/borrows/  -> returns all borrow records as JSON (200)
# POST /api/borrows/  -> creates a borrow record (201), or returns errors (400)
#   POST body example: {"student_id": 1, "equipment_id": 2, "due_date": "2026-12-31"}
def api_borrow_list(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Authentication required."}, status=401)

    # ----- GET: list all borrow records -----
    if request.method == "GET":
        records = BorrowRecord.objects.select_related("student", "equipment")
        results = []
        for record in records:
            results.append({
                "id": record.id,
                "student_name": record.student.student_name,
                "equipment_name": record.equipment.name,
                "date_borrowed": record.date_borrowed.isoformat(),
                "due_date": record.due_date.isoformat(),
                "date_returned": record.date_returned.isoformat() if record.date_returned else None,
                "status": record.status,
                "display_status": record.display_status,
                "is_overdue": record.is_overdue,
            })
        return JsonResponse({"count": len(results), "results": results}, status=200)

    # ----- POST: create a new borrow record -----
    if request.method == "POST":
        # Read the JSON body sent by the client.
        try:
            data = json.loads(request.body)
        except ValueError:
            return JsonResponse({"error": "Invalid JSON body."}, status=400)
        if not isinstance(data, dict):
            return JsonResponse({"error": "JSON body must be an object."}, status=400)

        # Reuse the same form as the "New Borrow" page, so the same rules apply:
        # equipment must be Available, and the due date cannot be before today.
        form = BorrowRecordForm({
            "student": data.get("student_id"),
            "equipment": data.get("equipment_id"),
            "due_date": data.get("due_date"),
        })
        if not form.is_valid():
            # form.errors looks like {"due_date": ["Due date cannot be ..."]}
            details = {}
            for field, errors in form.errors.items():
                details[field] = list(errors)
            return JsonResponse(
                {"error": "Invalid borrow data.", "details": details}, status=400
            )

        # Save the record and mark the equipment as Borrowed.
        record = create_borrow(
            form.cleaned_data["student"],
            form.cleaned_data["equipment"],
            form.cleaned_data["due_date"],
        )
        return JsonResponse({
            "message": "Borrow record created.",
            "id": record.id,
            "student_name": record.student.student_name,
            "equipment_name": record.equipment.name,
            "date_borrowed": record.date_borrowed.isoformat(),
            "due_date": record.due_date.isoformat(),
            "date_returned": None,
            "status": record.status,
            "display_status": record.display_status,
            "is_overdue": record.is_overdue,
        }, status=201)

    # Any other method (PUT, DELETE, ...) is not allowed.
    return JsonResponse({"error": "Method not allowed."}, status=405)


# POST /api/borrows/<id>/return/
# Marks a borrow record as Returned and makes the equipment Available again.
def api_borrow_return(request, pk):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Authentication required."}, status=401)
    if request.method != "POST":
        return JsonResponse({"error": "Method not allowed."}, status=405)

    # Find the record, or return 404 as JSON.
    try:
        record = BorrowRecord.objects.select_related("student", "equipment").get(pk=pk)
    except BorrowRecord.DoesNotExist:
        return JsonResponse({"error": "Borrow record not found."}, status=404)

    # A record cannot be returned twice.
    if record.status == BorrowRecord.STATUS_RETURNED:
        return JsonResponse({"error": "This item has already been returned."}, status=400)

    record = return_borrow(record)
    return JsonResponse({
        "message": f'"{record.equipment.name}" was marked as returned.',
        "id": record.id,
        "student_name": record.student.student_name,
        "equipment_name": record.equipment.name,
        "date_borrowed": record.date_borrowed.isoformat(),
        "due_date": record.due_date.isoformat(),
        "date_returned": record.date_returned.isoformat(),
        "status": record.status,
        "display_status": record.display_status,
        "is_overdue": record.is_overdue,
    }, status=200)
