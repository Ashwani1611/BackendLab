from datetime import date
from rest_framework import serializers
from .models import Customer , Order

class CustomerSerializer(serializers.ModelSerializer):
    orders = serializers.StringRelatedField(many=True, read_only=True)
    def validate_date_of_birth(self, value):
        if value > date.today():
            raise serializers.ValidationError(
                "Date of birth cannot be in the future."
            )
        return value

    class Meta:
        model = Customer
        fields = ["id","first_name","last_name","full_name","email","phone","company",
                  "date_of_birth","is_active","orders","created_at","updated_at",]
        read_only_fields = ["id","full_name","created_at","updated_at",]
class OrderSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(
        source="customer.full_name",
        read_only=True
    )
    class Meta:
        model = Order
        fields = ["id","order_number","customer","customer_name","amount","status","created_at","updated_at",]
        read_only_fields = ["id","customer_name","created_at","updated_at",]
