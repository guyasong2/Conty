# accounts/admin.py
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import Profile

User = get_user_model()


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "full_name",
        "job_title",
        "company",
        "updated_at",
    )
    search_fields = (
        "user__username",
        "user__email",
        "full_name",
        "job_title",
        "company",
    )
    raw_id_fields = ("user",)


# Optional: show Profile inline on the User admin
class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    verbose_name_plural = "profile"
    fk_name = "user"


class UserAdmin(BaseUserAdmin):
    inlines = (ProfileInline,)


# Re-register User with the inline attached
admin.site.unregister(User)
admin.site.register(User, UserAdmin)