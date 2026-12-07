from django import forms

from .models import Student


# Form for adding and editing a student.
# ModelForm builds the fields from the Student model automatically.
class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ["student_name", "student_number", "program", "year_level", "email"]
        labels = {
            "student_name": "Full Name",
            "student_number": "Student Number",
            "year_level": "Year Level",
        }

    # Adds Bootstrap classes to every field so the form looks styled.
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"
