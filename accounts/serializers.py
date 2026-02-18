"""Serializers for user signup, login, update, and listing."""

from rest_framework import serializers

from .models import User


class SignupSerializer(serializers.ModelSerializer):
    """Serializer for user registration."""

    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = [
            "id", "name", "email", "mobile", "profile_image",
            "password", "latitude", "longitude",
        ]

    def validate_mobile(self, value):
        if not value.isdigit() or len(value) < 10:
            raise serializers.ValidationError("Enter a valid mobile number (at least 10 digits).")
        return value

    def validate_latitude(self, value):
        if not -90 <= value <= 90:
            raise serializers.ValidationError("Latitude must be between -90 and 90.")
        return value

    def validate_longitude(self, value):
        if not -180 <= value <= 180:
            raise serializers.ValidationError("Longitude must be between -180 and 180.")
        return value

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class OTPVerifySerializer(serializers.Serializer):
    """Serializer for OTP verification."""

    email = serializers.EmailField()
    otp = serializers.CharField(max_length=6)


class LoginSerializer(serializers.Serializer):
    """Serializer for user login."""

    email = serializers.EmailField()
    password = serializers.CharField()


class UserUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating user details (Task 3)."""

    class Meta:
        model = User
        fields = ["name", "mobile", "profile_image", "latitude", "longitude"]

    def validate_mobile(self, value):
        if not value.isdigit() or len(value) < 10:
            raise serializers.ValidationError("Enter a valid mobile number (at least 10 digits).")
        return value


class UserListSerializer(serializers.ModelSerializer):
    """Serializer for listing users."""

    class Meta:
        model = User
        fields = [
            "id", "name", "email", "mobile", "profile_image",
            "latitude", "longitude", "created_at",
        ]
