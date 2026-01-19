# contacts/admin.py
from django.contrib import admin
from .models import Contact


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "email",
        "phone",
        "country",
        "owner",
        "created_at",
    )
    list_filter = (
        "country",
        "owner",
        "created_at",
    )
    search_fields = (
        "name",
        "email",
        "phone",
        "country",
        "notes",
        "owner__username",
        "owner__email",
    )
    raw_id_fields = ("owner",)
    ordering = ("name",)