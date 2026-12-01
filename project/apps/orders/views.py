from decimal import Decimal
from django.db import transaction
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework import generics, permissions, status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.cart.models import Cart
from apps.catalog.models import Product
from .models import Order, OrderItem
from .serializers import (
    OrderCreateSerializer,
    OrderSerializer,
    OrderStatusUpdateSerializer,
)


class OrderListCreateView(generics.ListCreateAPIView):
    """List user's orders or place a new order from the current shopping cart."""

    permission_classes = (permissions.IsAuthenticated,)

    def get_serializer_class(self):
        if self.request.method == "POST":
            return OrderCreateSerializer
        return OrderSerializer

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Order.objects.none()
        qs = Order.objects.select_related("shipping_address").prefetch_related("items")
        if self.request.user.is_staff:
            return qs
        return qs.filter(user=self.request.user)

    @extend_schema(request=OrderCreateSerializer, responses={201: OrderSerializer})
    def create(self, request, *args, **kwargs):
        serializer = OrderCreateSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        address = serializer.context["address"]

        cart = Cart.objects.filter(user=request.user).first()
        if not cart or not cart.items.exists():
            raise ValidationError({"detail": "Your shopping cart is empty."})

        with transaction.atomic():
            cart_items = list(cart.items.select_related("product"))
            product_ids = [item.product_id for item in cart_items]
            locked_products = {
                p.id: p for p in Product.objects.select_for_update().filter(id__in=product_ids)
            }

            total_amount = Decimal("0.00")
            for item in cart_items:
                product = locked_products[item.product_id]
                if not product.is_active:
                    raise ValidationError(
                        {"detail": f"Product '{product.name}' is no longer available."}
                    )
                if item.quantity > product.stock:
                    raise ValidationError(
                        {"detail": f"Insufficient stock for '{product.name}'."}
                    )
                total_amount += product.price * item.quantity

            order = Order.objects.create(
                user=request.user,
                shipping_address=address,
                total_amount=total_amount,
            )

            order_items = []
            for item in cart_items:
                product = locked_products[item.product_id]
                order_items.append(
                    OrderItem(
                        order=order,
                        product=product,
                        product_name=product.name,
                        unit_price=product.price,
                        quantity=item.quantity,
                    )
                )
                product.stock -= item.quantity
                product.save(update_fields=["stock", "updated_at"])

            OrderItem.objects.bulk_create(order_items)
            cart.items.all().delete()

        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)


class OrderDetailView(generics.RetrieveAPIView):
    """Retrieve details of a specific order."""

    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = OrderSerializer

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Order.objects.none()
        qs = Order.objects.select_related("shipping_address").prefetch_related("items")
        if self.request.user.is_staff:
            return qs
        return qs.filter(user=self.request.user)


class OrderCancelView(APIView):
    """Cancel a PENDING order and restore product stock."""

    permission_classes = (permissions.IsAuthenticated,)

    @extend_schema(request=None, responses=OrderSerializer)
    def post(self, request, pk):
        with transaction.atomic():
            order = get_object_or_404(
                Order.objects.select_for_update(), pk=pk, user=request.user
            )
            if order.status != Order.Status.PENDING:
                raise ValidationError(
                    {"detail": "Only pending orders can be cancelled."}
                )

            for item in order.items.select_related("product"):
                product = Product.objects.select_for_update().get(pk=item.product_id)
                product.stock += item.quantity
                product.save(update_fields=["stock", "updated_at"])

            order.status = Order.Status.CANCELLED
            order.save(update_fields=["status", "updated_at"])

        return Response(OrderSerializer(order).data)


class OrderStatusUpdateView(APIView):
    """Admin-only endpoint to update order fulfillment status."""

    permission_classes = (permissions.IsAdminUser,)

    @extend_schema(request=OrderStatusUpdateSerializer, responses=OrderSerializer)
    def patch(self, request, pk):
        order = get_object_or_404(Order, pk=pk)
        serializer = OrderStatusUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        order.status = serializer.validated_data["status"]
        order.save(update_fields=["status", "updated_at"])
        return Response(OrderSerializer(order).data)
