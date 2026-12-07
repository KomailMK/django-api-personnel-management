import math

from django.core.exceptions import ValidationError
from django.db import models


class PersonQuerySet(models.QuerySet):
    """Reusable query helpers for filtering personnel records."""

    def for_department(self, department: str):
        return self.filter(department__iexact=department.strip())

    def created_between(self, start, end):
        return self.filter(created_at__gte=start, created_at__lt=end)


class Person(models.Model):
    """Registered personnel record with an associated biometric face encoding."""

    name = models.CharField(max_length=255)
    department = models.CharField(max_length=100, db_index=True)
    # Storing the face encoding as a JSON array
    # Requires MySQL 5.7.8+ for native JSON support
    face_encoding = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = PersonQuerySet.as_manager()

    @property
    def encoding_dimension(self) -> int:
        return len(self.face_encoding) if isinstance(self.face_encoding, list) else 0

    @property
    def display_label(self) -> str:
        return f"{self.name} ({self.department})"

    def clean(self):
        super().clean()
        if isinstance(self.name, str):
            self.name = self.name.strip()
        if isinstance(self.department, str):
            self.department = self.department.strip()

        errors = {}
        if not self.name:
            errors['name'] = 'Name cannot be blank.'
        if not self.department:
            errors['department'] = 'Department cannot be blank.'

        if not isinstance(self.face_encoding, list) or not self.face_encoding:
            errors['face_encoding'] = 'Face encoding must be a non-empty list of numbers.'
        elif any(
            isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(val)
            for val in self.face_encoding
        ):
            errors['face_encoding'] = 'All face encoding values must be finite numbers.'

        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return f"{self.name} - {self.department}"

    class Meta:
        db_table = 'personnel'
        verbose_name = 'Person'
        verbose_name_plural = 'Personnel'
        ordering = ['-created_at']