from decimal import Decimal
from unittest.mock import patch

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.catalog.models import Category, Product
from apps.orders.models import Order


class EcommerceEndToEndTests(APITestCase):
    """Full customer journey: Register -> Login -> Address -> Cart -> Order -> Razorpay -> Logout."""

    def setUp(self):
        self.category = Category.objects.create(name="Laptops")
        self.product = Product.objects.create(
            category=self.category,
            name="ProBook 14",
            sku="LAP-001",
            price=Decimal("55000.00"),
            stock=5,
        )

    @patch("apps.payments.views.create_razorpay_order")
    @patch("apps.payments.views.verify_razorpay_signature")
    def test_complete_ecommerce_checkout_flow(self, mock_verify, mock_create):
        mock_create.return_value = {
            "id": "order_rzp_e2e_1",
            "amount": 5500000,
            "currency": "INR",
        }
        mock_verify.return_value = None

        # 0. Root & Health Check
        self.assertEqual(self.client.get(reverse("root")).status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.get(reverse("health-check")).status_code, status.HTTP_200_OK)

        # 1. Register
        reg_res = self.client.post(
            reverse("auth-register"),
            {
                "username": "e2e_user",
                "email": "e2e@example.com",
                "password": "StrongPassword!123",
                "password_confirm": "StrongPassword!123",
            },
            format="json",
        )
        self.assertEqual(reg_res.status_code, status.HTTP_201_CREATED)

        # 2. JWT Login
        login_res = self.client.post(
            reverse("auth-login"),
            {"username": "e2e_user", "password": "StrongPassword!123"},
            format="json",
        )
        self.assertEqual(login_res.status_code, status.HTTP_200_OK)
        access = login_res.data["access"]
        refresh = login_res.data["refresh"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")

        # 3. Create Shipping Address
        addr_res = self.client.post(
            reverse("address-list"),
            {
                "full_name": "E2E User",
                "phone": "9876543210",
                "address_line_1": "42 Tech Park",
                "city": "Pune",
                "state": "MH",
                "postal_code": "411001",
                "is_default": True,
            },
            format="json",
        )
        self.assertEqual(addr_res.status_code, status.HTTP_201_CREATED)
        address_id = addr_res.data["id"]

        # 4. Browse Catalog
        prod_res = self.client.get(reverse("product-list"), {"search": "ProBook"})
        self.assertEqual(prod_res.status_code, status.HTTP_200_OK)
        self.assertEqual(prod_res.data["count"], 1)

        # 5. Add to Cart
        cart_res = self.client.post(
            reverse("cart-item-add"),
            {"product_id": self.product.id, "quantity": 1},
            format="json",
        )
        self.assertEqual(cart_res.status_code, status.HTTP_201_CREATED)

        # 6. Place Order
        order_res = self.client.post(
            reverse("order-list-create"),
            {"address_id": address_id},
            format="json",
        )
        self.assertEqual(order_res.status_code, status.HTTP_201_CREATED)
        order_id = order_res.data["id"]

        # 7. Create Razorpay Order & Verify Payment
        rzp_res = self.client.post(
            reverse("payment-create-order"), {"order_id": order_id}, format="json"
        )
        self.assertEqual(rzp_res.status_code, status.HTTP_200_OK)

        verify_res = self.client.post(
            reverse("payment-verify"),
            {
                "razorpay_order_id": "order_rzp_e2e_1",
                "razorpay_payment_id": "pay_rzp_e2e_1",
                "razorpay_signature": "valid_sig",
            },
            format="json",
        )
        self.assertEqual(verify_res.status_code, status.HTTP_200_OK)
        self.assertEqual(Order.objects.get(pk=order_id).status, Order.Status.PAID)

        # 8. Logout
        logout_res = self.client.post(
            reverse("auth-logout"), {"refresh": refresh}, format="json"
        )
        self.assertEqual(logout_res.status_code, status.HTTP_200_OK)
