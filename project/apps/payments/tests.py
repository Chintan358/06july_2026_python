import json
from decimal import Decimal
from unittest.mock import patch

import razorpay.errors
from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.accounts.models import Address
from apps.orders.models import Order
from .models import Payment


class PaymentAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="payer", password="StrongPassword!123")
        self.address = Address.objects.create(
            user=self.user,
            full_name="Payer",
            phone="9999999999",
            address_line_1="101 Main St",
            city="Delhi",
            state="DL",
            postal_code="110001",
        )
        self.order = Order.objects.create(
            user=self.user,
            shipping_address=self.address,
            total_amount=Decimal("1200.00"),
        )
        self.create_order_url = reverse("payment-create-order")
        self.verify_url = reverse("payment-verify")
        self.webhook_url = reverse("payment-webhook")

    @patch("apps.payments.views.create_razorpay_order")
    @patch("apps.payments.views.verify_razorpay_signature")
    def test_create_razorpay_order_and_verify_signature_success(
        self, mock_verify, mock_create
    ):
        mock_create.return_value = {
            "id": "order_rzp_test_123",
            "amount": 120000,
            "currency": "INR",
        }
        mock_verify.return_value = None

        self.client.force_authenticate(user=self.user)
        res = self.client.post(
            self.create_order_url, {"order_id": self.order.id}, format="json"
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["razorpay_order_id"], "order_rzp_test_123")
        self.assertEqual(res.data["amount"], 120000)

        verify_res = self.client.post(
            self.verify_url,
            {
                "razorpay_order_id": "order_rzp_test_123",
                "razorpay_payment_id": "pay_rzp_test_456",
                "razorpay_signature": "valid_sig",
            },
            format="json",
        )
        self.assertEqual(verify_res.status_code, status.HTTP_200_OK)

        self.order.refresh_from_db()
        payment = Payment.objects.get(razorpay_order_id="order_rzp_test_123")
        self.assertEqual(self.order.status, Order.Status.PAID)
        self.assertEqual(payment.status, Payment.Status.SUCCESS)

    @patch("apps.payments.views.verify_razorpay_signature")
    def test_verify_signature_failure_marks_payment_failed(self, mock_verify):
        Payment.objects.create(
            order=self.order,
            razorpay_order_id="order_rzp_fail_1",
            amount=Decimal("1200.00"),
        )
        mock_verify.side_effect = razorpay.errors.SignatureVerificationError("bad sig")

        self.client.force_authenticate(user=self.user)
        res = self.client.post(
            self.verify_url,
            {
                "razorpay_order_id": "order_rzp_fail_1",
                "razorpay_payment_id": "pay_bad",
                "razorpay_signature": "bad_sig",
            },
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        payment = Payment.objects.get(razorpay_order_id="order_rzp_fail_1")
        self.assertEqual(payment.status, Payment.Status.FAILED)

    @patch("apps.payments.views.verify_razorpay_webhook_signature")
    def test_webhook_payment_captured_marks_order_paid(self, mock_webhook_verify):
        mock_webhook_verify.return_value = None
        Payment.objects.create(
            order=self.order,
            razorpay_order_id="order_rzp_wh_1",
            amount=Decimal("1200.00"),
        )
        payload = {
            "event": "payment.captured",
            "payload": {
                "payment": {
                    "entity": {
                        "id": "pay_wh_999",
                        "order_id": "order_rzp_wh_1",
                    }
                }
            },
        }
        res = self.client.post(
            self.webhook_url,
            data=json.dumps(payload),
            content_type="application/json",
            HTTP_X_RAZORPAY_SIGNATURE="valid_wh_sig",
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, Order.Status.PAID)
