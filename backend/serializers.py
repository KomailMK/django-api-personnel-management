import math

from rest_framework import serializers

from .models import Person


class PersonSerializer(serializers.ModelSerializer):
    """Serializer for creating and retrieving personnel records with face encodings."""

    class Meta:
        model = Person
        fields = ['id', 'name', 'department', 'face_encoding', 'created_at']
        read_only_fields = ['id', 'created_at']
        extra_kwargs = {
            'name': {'allow_blank': False, 'trim_whitespace': True},
            'department': {'allow_blank': False, 'trim_whitespace': True},
        }

    def validate_name(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError('Name cannot be blank.')
        return cleaned

    def validate_department(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError('Department cannot be blank.')
        return cleaned

    def validate_face_encoding(self, value):
        if not isinstance(value, list) or not value:
            raise serializers.ValidationError('Face encoding must be a non-empty list of numbers.')

        normalized = []
        for idx, item in enumerate(value):
            if isinstance(item, bool) or not isinstance(item, (int, float)) or not math.isfinite(item):
                raise serializers.ValidationError(
                    f'Invalid numeric value at face_encoding index {idx}.'
                )
            normalized.append(float(item))
        return normalized


class PersonSummarySerializer(serializers.ModelSerializer):
    """Lightweight read-only serializer excluding biometric face_encoding vectors."""

    class Meta:
        model = Person
        fields = ['id', 'name', 'department', 'created_at']
        read_only_fields = fields