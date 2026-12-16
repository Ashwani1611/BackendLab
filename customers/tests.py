from django.contrib.auth.models import User

from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Customer, Order


class BaseAPITestCase(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="TestPassword123!"
        )

        self.staff_user = User.objects.create_user(
            username="staffuser",
            password="TestPassword123!",
            is_staff=True
        )

    def authenticate(self, user):
        refresh = RefreshToken.for_user(user)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}"
        )


# ============================================================
# AUTHENTICATION
# ============================================================

class AuthenticationAPITest(BaseAPITestCase):

    def test_customer_list_requires_authentication(self):

        response = self.client.get(
            "/api/v1/customers/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )


# ============================================================
# CUSTOMER CREATE
# ============================================================

class CustomerCreateAPITest(BaseAPITestCase):

    def test_normal_user_cannot_create_customer(self):

        self.authenticate(self.user)

        data = {
            "first_name": "New",
            "last_name": "Customer",
            "email": "normal.user@example.com"
        }

        response = self.client.post(
            "/api/v1/customers/",
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_staff_user_can_create_customer(self):

        self.authenticate(self.staff_user)

        data = {
            "first_name": "New",
            "last_name": "Customer",
            "email": "new.customer@example.com"
        }

        response = self.client.post(
            "/api/v1/customers/",
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertTrue(
            Customer.objects.filter(
                email="new.customer@example.com"
            ).exists()
        )


# ============================================================
# CUSTOMER READ
# ============================================================

class CustomerReadAPITest(BaseAPITestCase):

    def setUp(self):
        super().setUp()

        self.customer = Customer.objects.create(
            first_name="Rahul",
            last_name="Sharma",
            email="rahul.test@example.com"
        )

    def test_authenticated_user_can_read_customer(self):

        self.authenticate(self.user)

        response = self.client.get(
            f"/api/v1/customers/{self.customer.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    def test_nonexistent_customer_returns_404(self):

        self.authenticate(self.user)

        response = self.client.get(
            "/api/v1/customers/999999/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )


# ============================================================
# CUSTOMER UPDATE / OBJECT PERMISSION
# ============================================================

class CustomerUpdateAPITest(BaseAPITestCase):

    def setUp(self):
        super().setUp()

        self.customer = Customer.objects.create(
            first_name="Rahul",
            last_name="Sharma",
            email="update.test@example.com",
            company="Old Company"
        )

    def test_normal_user_cannot_patch_customer(self):

        self.authenticate(self.user)

        response = self.client.patch(
            f"/api/v1/customers/{self.customer.id}/",
            {
                "company": "Unauthorized Company"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

        self.customer.refresh_from_db()

        self.assertEqual(
            self.customer.company,
            "Old Company"
        )

    def test_staff_user_can_patch_customer(self):

        self.authenticate(self.staff_user)

        response = self.client.patch(
            f"/api/v1/customers/{self.customer.id}/",
            {
                "company": "Updated Company"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.customer.refresh_from_db()

        self.assertEqual(
            self.customer.company,
            "Updated Company"
        )


# ============================================================
# CUSTOMER DELETE
# ============================================================

class CustomerDeleteAPITest(BaseAPITestCase):

    def test_customer_without_orders_can_be_deleted(self):

        self.authenticate(self.staff_user)

        customer = Customer.objects.create(
            first_name="Test",
            last_name="Customer",
            email="delete.test@example.com"
        )

        response = self.client.delete(
            f"/api/v1/customers/{customer.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT
        )

        self.assertFalse(
            Customer.objects.filter(
                pk=customer.pk
            ).exists()
        )

    def test_customer_with_order_cannot_be_deleted(self):

        self.authenticate(self.staff_user)

        customer = Customer.objects.create(
            first_name="Protected",
            last_name="Customer",
            email="protected.test@example.com"
        )

        Order.objects.create(
            customer=customer,
            order_number="TEST-ORDER-001",
            amount=1000
        )

        response = self.client.delete(
            f"/api/v1/customers/{customer.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_409_CONFLICT
        )

        self.assertTrue(
            Customer.objects.filter(
                pk=customer.pk
            ).exists()
        )

    def test_normal_user_cannot_delete_customer(self):

        self.authenticate(self.user)

        customer = Customer.objects.create(
            first_name="Protected",
            last_name="Normal User",
            email="normal.delete@example.com"
        )

        response = self.client.delete(
            f"/api/v1/customers/{customer.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

        self.assertTrue(
            Customer.objects.filter(
                pk=customer.pk
            ).exists()
        )

    def test_delete_nonexistent_customer_returns_404(self):

        self.authenticate(self.staff_user)

        response = self.client.delete(
            "/api/v1/customers/999999/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )


# ============================================================
# SERIALIZER VALIDATION
# ============================================================

class CustomerValidationAPITest(BaseAPITestCase):

    def test_short_first_name_is_rejected(self):

        self.authenticate(self.staff_user)

        data = {
            "first_name": "A",
            "last_name": "Kumar",
            "email": "short.name@example.com"
        }

        response = self.client.post(
            "/api/v1/customers/",
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_duplicate_email_is_rejected(self):

        self.authenticate(self.staff_user)

        Customer.objects.create(
            first_name="Existing",
            last_name="Customer",
            email="duplicate@example.com"
        )

        data = {
            "first_name": "Another",
            "last_name": "Customer",
            "email": "duplicate@example.com"
        }

        response = self.client.post(
            "/api/v1/customers/",
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )