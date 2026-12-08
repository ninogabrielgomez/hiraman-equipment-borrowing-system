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
        # Lab examples shown inside the empty text boxes.
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "e.g. Beaker (250 mL) or Bunsen burner"}),
            "serial_number": forms.TextInput(attrs={"placeholder": "e.g. GL-005, MT-005, HE-005, HS-005"}),
        }

    # Adds Bootstrap classes: dropdowns use "form-select", others "form-control".
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if isinstance(field.widget, forms.Select):
                field.widget.attrs["class"] = "form-select"
            else:
                field.widget.attrs["class"] = "form-control"
