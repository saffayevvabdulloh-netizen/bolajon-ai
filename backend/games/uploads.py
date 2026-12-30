import uuid

from django.conf import settings
from django.core.files.base import ContentFile
from rest_framework import serializers

EXT = {"JPEG": "jpg", "PNG": "png", "WEBP": "webp"}


class ImageUploadSerializer(serializers.Serializer):
    image = serializers.ImageField()

    def validate_image(self, f):
        if f.size > settings.MAX_IMAGE_UPLOAD_BYTES:
            mb = settings.MAX_IMAGE_UPLOAD_BYTES // (1024 * 1024)
            raise serializers.ValidationError(f"Файл слишком большой (максимум {mb} МБ).")
        fmt = getattr(getattr(f, "image", None), "format", None)
        if fmt not in settings.ALLOWED_IMAGE_FORMATS:
            raise serializers.ValidationError("Допустимы только JPEG, PNG или WEBP.")
        f.ext = EXT[fmt]
        return f


def replace_image(instance, field_name, uploaded):
    """Save uploaded image under a random name; drop the old file."""
    field = getattr(instance, field_name)
    if field:
        field.delete(save=False)
    field.save(f"{uuid.uuid4().hex}.{uploaded.ext}", uploaded, save=False)


def copy_image(src_field, dst_instance, field_name):
    if not src_field:
        return
    ext = src_field.name.rsplit(".", 1)[-1]
    getattr(dst_instance, field_name).save(f"{uuid.uuid4().hex}.{ext}", ContentFile(src_field.read()), save=False)
