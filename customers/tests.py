from rest_framework.test import APITestCase
from .models import Customer, Order


class CustomerDeleteAPITest(APITestCase):

    def test_customer_without_orders_can_be_deleted(self):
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
            204
        )

        self.assertFalse(
            Customer.objects.filter(pk=customer.pk).exists()
        )

    def test_customer_with_order_cannot_be_deleted(self):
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
            409
        )

        self.assertTrue(
            Customer.objects.filter(pk=customer.pk).exists()
        )
        
    def test_delete_nonexistent_customer_returns_404(self):
        response = self.client.delete(
            "/api/v1/customers/999999/"
        )

        self.assertEqual(
            response.status_code,
            404
        )


class CustomerCreateAPITest(APITestCase):

    def test_customer_can_be_created(self):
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
            201
        )

        self.assertTrue(
            Customer.objects.filter(
                email="new.customer@example.com"
            ).exists()
        )