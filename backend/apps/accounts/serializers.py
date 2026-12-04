from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from apps.common.serializers import StrictFields
from apps.common.access import visible_packages
from apps.rfi.models import RFI
from apps.rfi.minimum import MIN_RFI_LENGTH
from .models import Company, User


class CompanySerializer(StrictFields, serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = ["id", "name"]


class UserSerializer(StrictFields, serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False, trim_whitespace=False)

    class Meta:
        model = User
        fields = ["id", "username", "first_name", "last_name", "email", "role", "company",
                  "is_active", "password"]

    def validate(self, data):
        user = self.instance or User()
        role = data.get("role", user.role)
        company = data.get("company", user.company)
        if role == "CONTRACTOR" and company is None:
            raise serializers.ValidationError({"company": "Contractors require a company."})
        if self.instance and RFI.objects.filter(owner=user).exists() and (
                role != user.role or company != user.company):
            raise serializers.ValidationError("A contractor with RFIs must retain their role and company.")
        if not self.instance and "password" not in data:
            raise serializers.ValidationError({"password": "Required for a new user."})
        if "password" in data:
            candidate = User(username=data.get("username", user.username), email=data.get("email", user.email))
            validate_password(data["password"], candidate)
        return data

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        if password is not None:
            instance.set_password(password)
        return super().update(instance, validated_data)


class MeSerializer(serializers.ModelSerializer):
    package_ids = serializers.PrimaryKeyRelatedField(source="memberships", many=True, read_only=True)
    minimum_rfi_length = serializers.IntegerField(read_only=True, default=MIN_RFI_LENGTH)

    class Meta:
        model = User
        fields = ["id", "username", "role", "company", "package_ids", "minimum_rfi_length"]

    def to_representation(self, instance):
        result = super().to_representation(instance)
        result["package_ids"] = list(instance.memberships.filter(package__in=visible_packages(instance))
                                     .values_list("package_id", flat=True))
        return result
