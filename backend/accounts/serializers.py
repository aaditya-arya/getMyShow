"""Validate account registration and email/password login."""

from uuid import uuid4

from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.validators import UniqueValidator
from rest_framework_simplejwt.tokens import AccessToken

User = get_user_model()


class RegistrationSerializer(serializers.ModelSerializer):
    # Keep the full name together in Django's existing name field.
    full_name = serializers.CharField(source="first_name", max_length=150)
    email = serializers.EmailField(
        max_length=254,
        validators=[
            UniqueValidator(
                queryset=User.objects.all(),
                lookup="iexact",
                message="An account with this email already exists.",
            )
        ],
    )
    password = serializers.CharField(write_only=True, trim_whitespace=False)
    confirm_password = serializers.CharField(write_only=True, trim_whitespace=False)

    class Meta:
        model = User
        fields = ("id", "full_name", "email", "password", "confirm_password")
        read_only_fields = ("id",)

    def validate_email(self, value):
        return value.lower()

    def validate(self, attrs):
        if attrs["password"] != attrs["confirm_password"]:
            raise serializers.ValidationError(
                {"confirm_password": "The passwords do not match."}
            )

        user = User(first_name=attrs["first_name"], email=attrs["email"])
        try:
            validate_password(attrs["password"], user=user)
        except DjangoValidationError as error:
            raise serializers.ValidationError({"password": error.messages}) from error

        return attrs

    def create(self, validated_data):
        validated_data.pop("confirm_password")
        # Django requires a username internally; visitors only supply their email.
        return User.objects.create_user(
            username=uuid4().hex,
            is_staff=False,
            is_superuser=False,
            **validated_data,
        )


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate(self, attrs):
        try:
            account = User.objects.get(email__iexact=attrs["email"])
        except (User.DoesNotExist, User.MultipleObjectsReturned) as error:
            # Match Django's dummy password check for an unknown account.
            User().set_password(attrs["password"])
            raise AuthenticationFailed("Invalid email or password.") from error

        user = authenticate(
            request=self.context.get("request"),
            username=account.get_username(),
            password=attrs["password"],
        )
        if user is None or not user.is_active:
            raise AuthenticationFailed("Invalid email or password.")

        return {
            "access": str(AccessToken.for_user(user)),
            "user": {
                "id": user.pk,
                "full_name": user.get_full_name(),
                "email": user.email,
                "role": "admin" if user.is_staff else "customer",
            },
        }
