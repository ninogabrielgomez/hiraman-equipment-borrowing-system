from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render

from .forms import EquipmentForm
from .models import Equipment


# Shows the equipment page. The table rows are loaded by JavaScript
# (static/js/equipment_search.js) from the JSON API, so here we only
# send the category choices for the filter dropdown.
@login_required
def equipment_list(request):
    return render(
        request,
        "equipment/equipment_list.html",
        {"categories": Equipment.CATEGORY_CHOICES},
    )


# Shows an empty form (GET) and saves new equipment (POST).
@login_required
def equipment_create(request):
    if request.method == "POST":
        form = EquipmentForm(request.POST)
        if form.is_valid():
            item = form.save()
            messages.success(request, f'Equipment "{item.name}" was added.')
            return redirect("equipment:list")
        messages.error(request, "Please correct the errors below.")
    else:
        form = EquipmentForm()
    return render(request, "equipment/equipment_form.html", {"form": form, "title": "Add Equipment"})


# Shows the form filled with the equipment's data (GET) and saves changes (POST).
@login_required
def equipment_update(request, pk):
    item = get_object_or_404(Equipment, pk=pk)
    if request.method == "POST":
        form = EquipmentForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, f'Equipment "{item.name}" was updated.')
            return redirect("equipment:list")
        messages.error(request, "Please correct the errors below.")
    else:
        form = EquipmentForm(instance=item)
    return render(request, "equipment/equipment_form.html", {"form": form, "title": "Edit Equipment"})


# Shows a confirmation page (GET) and deletes the equipment (POST).
# Equipment with borrow records cannot be deleted (PROTECT), so we show an error.
@login_required
def equipment_delete(request, pk):
    item = get_object_or_404(Equipment, pk=pk)
    if request.method == "POST":
        try:
            item.delete()
            messages.success(request, f'Equipment "{item.name}" was deleted.')
        except ProtectedError:
            messages.error(
                request,
                f'Cannot delete "{item.name}" because it has borrow records.',
            )
        return redirect("equipment:list")
    return render(request, "equipment/equipment_confirm_delete.html", {"item": item})
