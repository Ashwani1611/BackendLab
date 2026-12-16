from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import Customer, Order
from .serializers import CustomerSerializer, OrderSerializer
from .pagination import CustomerPagination

from rest_framework.exceptions import ValidationError
from django.db.models.deletion import ProtectedError
from django.db import IntegrityError, transaction

from .permissions import (
    IsAuthenticatedReadStaffWrite,
    IsStaffOrReadOnlyObject,
)
from rest_framework_simplejwt.views import TokenObtainPairView

from .throttles import LoginRateThrottle
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken

# ============================================================
# CUSTOMER LIST + CREATE
# GET  /api/v1/customers/
# POST /api/v1/customers/
# ============================================================

class CustomerListCreateAPIView(APIView):
    permission_classes = [IsAuthenticatedReadStaffWrite]

    def get(self, request):
        customers = Customer.objects.prefetch_related("orders")

        is_active = request.query_params.get("is_active")
        search = request.query_params.get("search")
       
        # Search
       
        if search:
            customers = customers.filter(
                Q(first_name__icontains=search)
                | Q(last_name__icontains=search)
                | Q(email__icontains=search)
                | Q(company__icontains=search)
            )
       
        # is_active filter
        
        if is_active is not None:
            if is_active.lower() == "true":
                customers = customers.filter(is_active=True)

            elif is_active.lower() == "false":
                customers = customers.filter(is_active=False)

            else:
                raise ValidationError({
                    "is_active": "Must be either 'true' or 'false'."
                })
       
        # Ordering
       
        ordering = request.query_params.get("ordering")

        allowed_ordering_fields = {
            "first_name",
            "last_name",
            "email",
            "company",
            "created_at",
            "updated_at",
        }

        if ordering:
            field_name = ordering.lstrip("-")

            if field_name not in allowed_ordering_fields:
                raise ValidationError({
                    "ordering": f"Invalid ordering field: {field_name}"
                })

            customers = customers.order_by(ordering, "id")

        # -------------------------
        # Pagination
        # -------------------------
        paginator = CustomerPagination()

        page = paginator.paginate_queryset(
            customers,
            request
        )

        serializer = CustomerSerializer(
            page,
            many=True
        )

        return paginator.get_paginated_response(
            serializer.data
        )

    def post(self, request):

        serializer = CustomerSerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        try:
            with transaction.atomic():
                serializer.save()

        except IntegrityError:
            return Response(
                {
                    "detail": "A database constraint was violated."
                },
                status=status.HTTP_409_CONFLICT
            )

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )


# ============================================================
# CUSTOMER DETAIL
# GET    /api/v1/customers/<pk>/
# PUT    /api/v1/customers/<pk>/
# PATCH  /api/v1/customers/<pk>/
# DELETE /api/v1/customers/<pk>/
# ============================================================

class CustomerDetailAPIView(APIView):

    # Authenticated users can READ an object.
    # Only staff users can modify/delete an object.
    permission_classes = [IsStaffOrReadOnlyObject]

    def get_object(self, pk):

        customer = get_object_or_404(
            Customer,
            pk=pk
        )

        # IMPORTANT:
        # Because we're using APIView manually,
        # we manually trigger object-level permissions.
        self.check_object_permissions(
            self.request,
            customer
        )

        return customer

    # -------------------------
    # GET customer
    # -------------------------
    def get(self, request, pk):

        customer = self.get_object(pk)

        serializer = CustomerSerializer(
            customer
        )

        return Response(
            serializer.data
        )

    # -------------------------
    # PUT customer
    # Full update
    # -------------------------
    def put(self, request, pk):

        customer = self.get_object(pk)

        serializer = CustomerSerializer(
            customer,
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        serializer.save()

        return Response(
            serializer.data
        )

    # -------------------------
    # PATCH customer
    # Partial update
    # -------------------------
    def patch(self, request, pk):

        customer = self.get_object(pk)

        serializer = CustomerSerializer(
            customer,
            data=request.data,
            partial=True
        )

        serializer.is_valid(
            raise_exception=True
        )

        serializer.save()

        return Response(
            serializer.data
        )

    # -------------------------
    # DELETE customer
    # -------------------------
    def delete(self, request, pk):

        customer = self.get_object(pk)

        try:
            customer.delete()

        except ProtectedError:
            return Response(
                {
                    "detail":
                    "This customer cannot be deleted because they have related orders."
                },
                status=status.HTTP_409_CONFLICT
            )

        return Response(
            status=status.HTTP_204_NO_CONTENT
        )


# ============================================================
# ORDER LIST
# GET /api/v1/orders/
# ============================================================

class OrderListAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        orders = Order.objects.select_related("customer")
        serializer = OrderSerializer(orders, many=True)
        return Response(serializer.data)


    
class SecureTokenObtainPairView(TokenObtainPairView):
    throttle_classes = [LoginRateThrottle]


class LogoutAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get("refresh")

        if not refresh_token:
            return Response(
                {"detail": "Refresh token is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            token = RefreshToken(refresh_token)
            token.blacklist()

        except Exception:
            return Response(
                {"detail": "Invalid refresh token."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            {"detail": "Logout successful."},
            status=status.HTTP_200_OK,
        )