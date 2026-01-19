from django import forms
from .models import Contact


class ContactForm(forms.ModelForm):
    class Meta:
        model = Contact
        fields = ["name", "email", "phone", "country", "notes"]


class ContactImportForm(forms.Form):
    file = forms.FileField(
        label="CSV file",
        help_text="CSV with columns: name, email, phone, country, notes",
    )