import json
import razorpay.errors
from django.conf import settings
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.orders.models import Order
from .models import Payment
from .serializers import CreateRazorpayOrderSerializer, VerifyPaymentSerializer
from .services import (
    create_razorpay_order,
    verify_razorpay_signature,
    verify_razorpay_webhook_signature,
)


class CreateRazorpayOrderView(APIView):
    """Create a Razorpay order for a PENDING customer order."""

    permission_classes = (permissions.IsAuthenticated,)

    @extend_schema(request=CreateRazorpayOrderSerializer, responses={200: OpenApiTypes.OBJECT})
    def post(self, request):
        serializer = CreateRazorpayOrderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        order = get_object_or_404(
            Order, pk=serializer.validated_data["order_id"], user=request.user
        )
        if order.status != Order.Status.PENDING:
            return Response(
                {"detail": "Payment can only be initiated for pending orders."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        rzp_order = create_razorpay_order(order)
        Payment.objects.create(
            order=order,
            razorpay_order_id=rzp_order["id"],
            amount=order.total_amount,
            currency=rzp_order.get("currency", "INR"),
            status=Payment.Status.PENDING,
        )

        return Response(
            {
                "order_id": order.id,
                "order_number": order.order_number,
                "razorpay_order_id": rzp_order["id"],
                "amount": rzp_order["amount"],
                "currency": rzp_order.get("currency", "INR"),
                "key_id": settings.RAZORPAY_KEY_ID,
            },
            status=status.HTTP_200_OK,
        )


class VerifyPaymentView(APIView):
    """Verify Razorpay HMAC-SHA256 signature and mark Order as PAID."""

    permission_classes = (permissions.IsAuthenticated,)

    @extend_schema(request=VerifyPaymentSerializer, responses={200: OpenApiTypes.OBJECT})
    def post(self, request):
        serializer = VerifyPaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        rzp_order_id = serializer.validated_data["razorpay_order_id"]
        rzp_payment_id = serializer.validated_data["razorpay_payment_id"]
        rzp_signature = serializer.validated_data["razorpay_signature"]

        payment = get_object_or_404(
            Payment.objects.select_related("order"),
            razorpay_order_id=rzp_order_id,
            order__user=request.user,
        )

        try:
            verify_razorpay_signature(rzp_order_id, rzp_payment_id, rzp_signature)
        except razorpay.errors.SignatureVerificationError:
            payment.status = Payment.Status.FAILED
            payment.save(update_fields=["status", "updated_at"])
            return Response(
                {"detail": "Invalid Razorpay payment signature."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        with transaction.atomic():
            payment.razorpay_payment_id = rzp_payment_id
            payment.razorpay_signature = rzp_signature
            payment.status = Payment.Status.SUCCESS
            payment.save(
                update_fields=[
                    "razorpay_payment_id",
                    "razorpay_signature",
                    "status",
                    "updated_at",
                ]
            )

            order = payment.order
            if order.status == Order.Status.PENDING:
                order.status = Order.Status.PAID
                order.save(update_fields=["status", "updated_at"])

        return Response(
            {"detail": "Payment verified successfully.", "order_number": order.order_number},
            status=status.HTTP_200_OK,
        )


@method_decorator(csrf_exempt, name="dispatch")
class RazorpayWebhookView(APIView):
    """Handle asynchronous Razorpay webhook events idempotently."""

    permission_classes = (permissions.AllowAny,)
    authentication_classes = ()

    @extend_schema(request=OpenApiTypes.OBJECT, responses={200: OpenApiTypes.OBJECT})
    def post(self, request):
        signature = request.headers.get("X-Razorpay-Signature", "")
        raw_body = request.body.decode("utf-8")

        try:
            verify_razorpay_webhook_signature(raw_body, signature)
        except razorpay.errors.SignatureVerificationError:
            return Response(
                {"detail": "Invalid webhook signature."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        payload = json.loads(raw_body)
        event = payload.get("event")
        payment_entity = payload.get("payload", {}).get("payment", {}).get("entity", {})
        rzp_order_id = payment_entity.get("order_id")
        rzp_payment_id = payment_entity.get("id", "")

        if not rzp_order_id:
            return Response({"status": "ignored"}, status=status.HTTP_200_OK)

        payment = Payment.objects.select_related("order").filter(
            razorpay_order_id=rzp_order_id
        ).first()
        if not payment:
            return Response({"status": "ignored"}, status=status.HTTP_200_OK)

        with transaction.atomic():
            if event == "payment.captured" and payment.status != Payment.Status.SUCCESS:
                payment.razorpay_payment_id = rzp_payment_id
                payment.status = Payment.Status.SUCCESS
                payment.save(update_fields=["razorpay_payment_id", "status", "updated_at"])
                if payment.order.status == Order.Status.PENDING:
                    payment.order.status = Order.Status.PAID
                    payment.order.save(update_fields=["status", "updated_at"])
            elif event == "payment.failed" and payment.status == Payment.Status.PENDING:
                payment.razorpay_payment_id = rzp_payment_id
                payment.status = Payment.Status.FAILED
                payment.save(update_fields=["razorpay_payment_id", "status", "updated_at"])

        return Response({"status": "ok"}, status=status.HTTP_200_OK)
