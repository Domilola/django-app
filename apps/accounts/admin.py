from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .forms import CustomUserChangeForm, CustomUserCreationForm
from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    add_form = CustomUserCreationForm
    form = CustomUserChangeForm
    model = CustomUser
    list_display = ("username", "email", "first_name", "last_name", "is_staff", "phone")
    fieldsets = UserAdmin.fieldsets + (
        ("Додатково", {"fields": ("phone", "avatar")}),
    )
