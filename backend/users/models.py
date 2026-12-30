import uuid

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        TEACHER = "teacher", "Учитель"
        STUDENT = "student", "Ученик"

    role = models.CharField(max_length=20, choices=Role.choices)

    telegram_id = models.BigIntegerField(null=True, blank=True, unique=True)
    telegram_token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)

    # Key of a preset avatar chosen on the frontend (no image uploads for kids).
    avatar = models.CharField(max_length=32, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def is_teacher(self):
        return self.role == self.Role.TEACHER

    @property
    def is_student(self):
        return self.role == self.Role.STUDENT

    @property
    def display_name(self):
        return self.get_full_name().strip() or self.username


class VerificationCode(models.Model):
    class CodeType(models.TextChoices):
        REGISTER = "register", "Регистрация"
        RESET_PASSWORD = "reset_password", "Сброс пароля"

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="verification_codes")
    code = models.CharField(max_length=6)
    code_type = models.CharField(max_length=20, choices=CodeType.choices)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)
    # wrong guesses so far; the code is burned after VERIFICATION_MAX_ATTEMPTS
    attempts = models.PositiveSmallIntegerField(default=0)

    class Meta:
        indexes = [models.Index(fields=["user", "code_type", "is_used"])]
