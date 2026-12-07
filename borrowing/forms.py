from django import forms
from django.utils import timezone

from equipment.models import Equipment

from .models import BorrowRecord


# Adds Bootstrap classes to every field of a form.
# Dropdowns use "form-select", other inputs use "form-control".
def add_bootstrap_classes(form):
    for field in form.fields.values():
        if isinstance(field.widget, forms.Select):
            field.widget.attrs["class"] = "form-select"
        else:
            field.widget.attrs["class"] = "form-control"


# Form for creating a NEW borrow record (student, equipment, due date).
# The date borrowed is automatically today.
class BorrowRecordForm(forms.ModelForm):
    class Meta:
        model = BorrowRecord
        fields = ["student", "equipment", "due_date"]
        widgets = {
            # type="date" shows the browser's date picker.
            "due_date": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
        }

    # The equipment dropdown shows only Available equipment.
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["equipment"].queryset = Equipment.objects.filter(
            status=Equipment.STATUS_AVAILABLE
        )
        # Clear message if someone sends equipment that is not in the list.
        self.fields["equipment"].error_messages["invalid_choice"] = (
            "This equipment is not available. It may already be borrowed."
        )
        add_bootstrap_classes(self)

    # Checks again that the chosen equipment is still Available.
    def clean_equipment(self):
        equipment = self.cleaned_data["equipment"]
        if equipment.status != Equipment.STATUS_AVAILABLE:
            raise forms.ValidationError(
                "This equipment is not available. It may already be borrowed."
            )
        return equipment

    # The due date cannot be before the date borrowed (today).
    def clean_due_date(self):
        due_date = self.cleaned_data["due_date"]
        if due_date < timezone.localdate():
            raise forms.ValidationError("Due date cannot be before the date borrowed (today).")
        return due_date


# Form for EDITING a borrow record.
# Only the student and the due date can be changed (not the equipment).
class BorrowUpdateForm(forms.ModelForm):
    class Meta:
        model = BorrowRecord
        fields = ["student", "due_date"]
        widgets = {
            "due_date": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
        }

    # Adds the Bootstrap classes to the fields.
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        add_bootstrap_classes(self)

    # The due date cannot be before the record's date borrowed.
    def clean_due_date(self):
        due_date = self.cleaned_data["due_date"]
        if due_date < self.instance.date_borrowed:
            raise forms.ValidationError("Due date cannot be before the date borrowed.")
        return due_date
