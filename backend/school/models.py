import secrets

from django.conf import settings
from django.db import IntegrityError, models

# no 0/O/1/I/L - kids type these codes by hand
JOIN_ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
JOIN_CODE_LENGTH = 6


def generate_join_code():
    return "".join(secrets.choice(JOIN_ALPHABET) for _ in range(JOIN_CODE_LENGTH))


class Classroom(models.Model):
    teacher = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="classrooms")
    name = models.CharField(max_length=100)
    join_code = models.CharField(max_length=JOIN_CODE_LENGTH, unique=True, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if self.join_code:
            return super().save(*args, **kwargs)
        for _ in range(10):  # collision-safe: unique constraint is the arbiter
            self.join_code = generate_join_code()
            try:
                from django.db import transaction

                with transaction.atomic():
                    return super().save(*args, **kwargs)
            except IntegrityError:
                self.join_code = ""
        raise RuntimeError("Could not generate a unique join code")

    def regenerate_code(self):
        for _ in range(10):
            self.join_code = generate_join_code()
            try:
                from django.db import transaction

                with transaction.atomic():
                    self.save(update_fields=["join_code"])
                return
            except IntegrityError:
                continue
        raise RuntimeError("Could not generate a unique join code")


class Enrollment(models.Model):
    classroom = models.ForeignKey(Classroom, on_delete=models.CASCADE, related_name="enrollments")
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="enrollments")
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["classroom", "student"], name="uniq_enrollment")]
        ordering = ["student__first_name", "student__username"]
