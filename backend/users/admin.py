from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User, VerificationCode


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("username", "role", "is_active", "telegram_id", "created_at")
    list_filter = ("role", "is_active")
    fieldsets = UserAdmin.fieldsets + (("Platform", {"fields": ("role", "avatar", "telegram_id")}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("Platform", {"fields": ("role",)}),)


@admin.register(VerificationCode)
class VerificationCodeAdmin(admin.ModelAdmin):
    list_display = ("user", "code_type", "is_used", "attempts", "created_at", "expires_at")
    list_filter = ("code_type", "is_used")
    readonly_fields = ("code",)
