from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render

from .forms import StudentForm
from .models import Student


# Shows the list of all students in a table.
@login_required
def student_list(request):
    students = Student.objects.all()
    return render(request, "students/student_list.html", {"students": students})


# Shows an empty form (GET) and saves a new student (POST).
@login_required
def student_create(request):
    if request.method == "POST":
        form = StudentForm(request.POST)
        if form.is_valid():
            student = form.save()
            messages.success(request, f'Student "{student.student_name}" was added.')
            return redirect("students:list")
        messages.error(request, "Please correct the errors below.")
    else:
        form = StudentForm()
    return render(request, "students/student_form.html", {"form": form, "title": "Add Student"})


# Shows the form filled with the student's data (GET) and saves changes (POST).
@login_required
def student_update(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == "POST":
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, f'Student "{student.student_name}" was updated.')
            return redirect("students:list")
        messages.error(request, "Please correct the errors below.")
    else:
        form = StudentForm(instance=student)
    return render(request, "students/student_form.html", {"form": form, "title": "Edit Student"})


# Shows a confirmation page (GET) and deletes the student (POST).
# A student with borrow records cannot be deleted (PROTECT), so we show an error.
@login_required
def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == "POST":
        try:
            student.delete()
            messages.success(request, f'Student "{student.student_name}" was deleted.')
        except ProtectedError:
            messages.error(
                request,
                f'Cannot delete "{student.student_name}" because they have borrow records.',
            )
        return redirect("students:list")
    return render(request, "students/student_confirm_delete.html", {"student": student})
