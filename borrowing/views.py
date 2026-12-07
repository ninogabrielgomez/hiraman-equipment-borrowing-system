from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from equipment.models import Equipment

from .forms import BorrowRecordForm, BorrowUpdateForm
from .models import BorrowRecord
from .services import create_borrow


# Shows all borrow records in a table (newest first).
# select_related() loads the student and equipment in the same query.
@login_required
def borrow_list(request):
    records = BorrowRecord.objects.select_related("student", "equipment")
    return render(request, "borrowing/borrow_list.html", {"records": records})


# Shows an empty borrow form (GET) and creates a borrow record (POST).
# create_borrow() also marks the equipment as Borrowed.
@login_required
def borrow_create(request):
    if request.method == "POST":
        form = BorrowRecordForm(request.POST)
        if form.is_valid():
            record = create_borrow(
                form.cleaned_data["student"],
                form.cleaned_data["equipment"],
                form.cleaned_data["due_date"],
            )
            messages.success(
                request,
                f'"{record.equipment.name}" was borrowed by {record.student.student_name}.',
            )
            return redirect("borrowing:list")
        messages.error(request, "Please correct the errors below.")
    else:
        form = BorrowRecordForm()
    return render(
        request, "borrowing/borrow_form.html", {"form": form, "title": "New Borrow"}
    )


# Edits a borrow record. Only the student and due date can change.
@login_required
def borrow_update(request, pk):
    record = get_object_or_404(BorrowRecord, pk=pk)
    if request.method == "POST":
        form = BorrowUpdateForm(request.POST, instance=record)
        if form.is_valid():
            form.save()
            messages.success(request, "Borrow record was updated.")
            return redirect("borrowing:list")
        messages.error(request, "Please correct the errors below.")
    else:
        form = BorrowUpdateForm(instance=record)
    return render(
        request,
        "borrowing/borrow_form.html",
        {"form": form, "title": "Edit Borrow Record", "record": record},
    )


# Shows a confirmation page (GET) and deletes the record (POST).
# If the item was still borrowed, the equipment becomes Available again.
@login_required
def borrow_delete(request, pk):
    record = get_object_or_404(BorrowRecord, pk=pk)
    if request.method == "POST":
        if record.status == BorrowRecord.STATUS_BORROWED:
            record.equipment.status = Equipment.STATUS_AVAILABLE
            record.equipment.save()
        record.delete()
        messages.success(request, "Borrow record was deleted.")
        return redirect("borrowing:list")
    return render(request, "borrowing/borrow_confirm_delete.html", {"record": record})
