import csv
import io

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.http import HttpResponse
from django.urls import reverse_lazy
from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
    DeleteView,
    FormView,
)

from .forms import ContactForm, ContactImportForm
from .models import Contact


class OwnerQuerysetMixin(LoginRequiredMixin):
    def get_queryset(self):
        qs = super().get_queryset()
        return qs.filter(owner=self.request.user)


class ContactListView(OwnerQuerysetMixin, ListView):
    model = Contact
    template_name = "contacts/contact_list.html"
    context_object_name = "contacts"

    def get_queryset(self):
        qs = super().get_queryset()
        q = self.request.GET.get("q", "").strip()
        if q:
            qs = qs.filter(
                Q(name__icontains=q)
                | Q(email__icontains=q)
                | Q(phone__icontains=q)
                | Q(country__icontains=q)
            )
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["q"] = self.request.GET.get("q", "")
        return ctx


class ContactDetailView(OwnerQuerysetMixin, DetailView):
    model = Contact
    template_name = "contacts/contact_detail.html"
    context_object_name = "contact"


class ContactCreateView(LoginRequiredMixin, CreateView):
    model = Contact
    form_class = ContactForm
    template_name = "contacts/contact_form.html"
    success_url = reverse_lazy("contacts:list")

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class ContactUpdateView(OwnerQuerysetMixin, UpdateView):
    model = Contact
    form_class = ContactForm
    template_name = "contacts/contact_form.html"
    success_url = reverse_lazy("contacts:list")


class ContactDeleteView(OwnerQuerysetMixin, DeleteView):
    model = Contact
    template_name = "contacts/contact_confirm_delete.html"
    success_url = reverse_lazy("contacts:list")


class ContactImportView(LoginRequiredMixin, FormView):
    template_name = "contacts/contact_import.html"
    form_class = ContactImportForm
    success_url = reverse_lazy("contacts:list")

    def form_valid(self, form):
        upload = form.cleaned_data["file"]

        valid_types = {
            "text/csv",
            "application/vnd.ms-excel",
            "application/csv",
            "text/plain",
        }
        if upload.content_type not in valid_types:
            form.add_error("file", "Please upload a CSV file.")
            return self.form_invalid(form)

        try:
            data = upload.read().decode("utf-8")
        except UnicodeDecodeError:
            form.add_error("file", "Could not decode file as UTF-8 text.")
            return self.form_invalid(form)

        csv_file = io.StringIO(data)
        reader = csv.DictReader(csv_file)

        created = 0
        updated = 0

        for row in reader:
            name = (row.get("name") or row.get("Name") or "").strip()
            email = (row.get("email") or row.get("Email") or "").strip()
            phone = (row.get("phone") or row.get("Phone") or "").strip()
            country = (row.get("country") or row.get("Country") or "").strip()
            notes = (row.get("notes") or row.get("Notes") or "").strip()

            if not name and not email and not phone and not country:
                continue

            if phone.startswith('="') and phone.endswith('"'):
                phone = phone[2:-1].strip()

            if phone and "e" in phone.lower():
                try:
                    phone_float = float(phone)
                    phone = f"{phone_float:.0f}"
                except ValueError:
                    pass

            existing = None
            if email:
                existing = Contact.objects.filter(
                    owner=self.request.user,
                    email=email,
                ).first()

            if existing:
                if name:
                    existing.name = name
                if phone:
                    existing.phone = phone
                if country:
                    existing.country = country
                if notes:
                    existing.notes = notes
                existing.save()
                updated += 1
            else:
                Contact.objects.create(
                    owner=self.request.user,
                    name=name or "(no name)",
                    email=email,
                    phone=phone,
                    country=country,
                    notes=notes,
                )
                created += 1

        if created or updated:
            messages.success(
                self.request,
                f"Imported {created} new contact(s), updated {updated} existing contact(s).",
            )
        else:
            messages.info(
                self.request,
                "No valid contacts were found in the uploaded file.",
            )

        return super().form_valid(form)


@login_required
def export_contacts_csv(request):
    contacts = Contact.objects.filter(owner=request.user)

    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="contacts.csv"'

    writer = csv.writer(response)
    writer.writerow(["name", "email", "phone", "country", "notes"])

    for c in contacts:
        name = c.name or ""
        email = c.email or ""
        phone = c.phone or ""
        country = c.country or ""
        notes = c.notes or ""

        phone_for_csv = f'="{phone}"' if phone else ""

        writer.writerow([name, email, phone_for_csv, country, notes])

    return response