from datetime import date

from rest_framework import serializers

from .models import Customer, Order


class CustomerSerializer(serializers.ModelSerializer):

    orders = serializers.StringRelatedField(
        many=True,
        read_only=True
    )

    # -------------------------
    # First name validation
    # -------------------------
    def validate_first_name(self, value):
        value = value.strip()

        if len(value) < 2:
            raise serializers.ValidationError(
                "First name must contain at least 2 characters."
            )

        return value

    # -------------------------
    # Last name validation
    # -------------------------
    def validate_last_name(self, value):
        value = value.strip()

        if len(value) < 2:
            raise serializers.ValidationError(
                "Last name must contain at least 2 characters."
            )

        return value

    # -------------------------
    # Phone validation
    # -------------------------
    def validate_phone(self, value):

        if value:
            cleaned_phone = (
                value
                .replace("+", "")
                .replace(" ", "")
                .replace("-", "")
            )

            if not cleaned_phone.isdigit():
                raise serializers.ValidationError(
                    "Phone number must contain only numbers."
                )

        return value

    # -------------------------
    # Date of birth validation
    # -------------------------
    def validate_date_of_birth(self, value):

        if value is not None and value > date.today():
            raise serializers.ValidationError(
                "Date of birth cannot be in the future."
            )

        return value

    class Meta:
        model = Customer

        fields = [
            "id",
            "first_name",
            "last_name",
            "full_name",
            "email",
            "phone",
            "company",
            "date_of_birth",
            "is_active",
            "orders",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "full_name",
            "orders",
            "created_at",
            "updated_at",
        ]


class OrderSerializer(serializers.ModelSerializer):

    customer_name = serializers.CharField(
        source="customer.full_name",
        read_only=True
    )

    class Meta:
        model = Order

        fields = [
            "id",
            "order_number",
            "customer",
            "customer_name",
            "amount",
            "status",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "customer_name",
            "created_at",
            "updated_at",
        ]