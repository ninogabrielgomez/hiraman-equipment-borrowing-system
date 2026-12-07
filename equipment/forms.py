from django import forms

from .models import Equipment


# Form for adding and editing equipment.
# "status" is NOT in the form: it changes automatically when the
# equipment is borrowed or returned, so staff cannot set it by mistake.
class EquipmentForm(forms.ModelForm):
    class Meta:
        model = Equipment
        fields = ["name", "serial_number", "category"]
        labels = {
            "name": "Equipment Name",
            "serial_number": "Serial Number",
        }

    # Adds Bootstrap classes: dropdowns use "form-select", others "form-control".
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if isinstance(field.widget, forms.Select):
                field.widget.attrs["class"] = "form-select"
            else:
                field.widget.attrs["class"] = "form-control"
