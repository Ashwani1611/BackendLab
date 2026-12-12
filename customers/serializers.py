from datetime import date
from rest_framework import serializers
from .models import Customer

class CustomerSerializer(serializers.ModelSerializer):
    def validate_date_of_birth(self, value):
        if value > date.today():
            raise serializers.ValidationError(
                "Date of birth cannot be in the future."
            )
        return value

    class Meta:
        model = Customer
        fields = ["id","first_name","last_name","full_name","email","phone",
                  "company","date_of_birth","is_active","created_at","updated_at",]
        read_only_fields = ["id","full_name","created_at","updated_at",]
