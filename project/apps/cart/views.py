from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Cart, CartItem
from .serializers import (
    CartItemAddSerializer,
    CartItemUpdateSerializer,
    CartSerializer,
)


def _get_or_create_cart(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart


class CartDetailView(APIView):
    """Retrieve the authenticated user's shopping cart."""

    permission_classes = (permissions.IsAuthenticated,)

    @extend_schema(responses=CartSerializer)
    def get(self, request):
        cart = _get_or_create_cart(request.user)
        return Response(CartSerializer(cart).data)


class CartItemAddView(APIView):
    """Add a product to the cart or increment its quantity."""

    permission_classes = (permissions.IsAuthenticated,)

    @extend_schema(request=CartItemAddSerializer, responses=CartSerializer)
    def post(self, request):
        cart = _get_or_create_cart(request.user)
        serializer = CartItemAddSerializer(data=request.data, context={"cart": cart})
        serializer.is_valid(raise_exception=True)

        product = serializer.context["product"]
        quantity = serializer.validated_data["quantity"]

        item, created = CartItem.objects.get_or_create(
            cart=cart, product=product, defaults={"quantity": quantity}
        )
        if not created:
            item.quantity += quantity
            item.save(update_fields=["quantity", "updated_at"])

        return Response(CartSerializer(cart).data, status=status.HTTP_201_CREATED)


class CartItemUpdateDeleteView(APIView):
    """Update quantity or remove a specific item from the cart."""

    permission_classes = (permissions.IsAuthenticated,)

    @extend_schema(request=CartItemUpdateSerializer, responses=CartSerializer)
    def patch(self, request, item_id):
        cart = _get_or_create_cart(request.user)
        item = get_object_or_404(CartItem, pk=item_id, cart=cart)
        serializer = CartItemUpdateSerializer(data=request.data, context={"item": item})
        serializer.is_valid(raise_exception=True)

        item.quantity = serializer.validated_data["quantity"]
        item.save(update_fields=["quantity", "updated_at"])
        return Response(CartSerializer(cart).data)

    @extend_schema(responses=CartSerializer)
    def delete(self, request, item_id):
        cart = _get_or_create_cart(request.user)
        item = get_object_or_404(CartItem, pk=item_id, cart=cart)
        item.delete()
        return Response(CartSerializer(cart).data)


class CartClearView(APIView):
    """Remove all items from the authenticated user's cart."""

    permission_classes = (permissions.IsAuthenticated,)

    @extend_schema(responses=CartSerializer)
    def delete(self, request):
        cart = _get_or_create_cart(request.user)
        cart.items.all().delete()
        return Response(CartSerializer(cart).data)
