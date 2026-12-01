from rest_framework import serializers

from apps.catalog.models import Product
from .models import Cart, CartItem


class CartItemSerializer(serializers.ModelSerializer):
    product_id = serializers.IntegerField(source="product.id", read_only=True)
    product_name = serializers.CharField(source="product.name", read_only=True)
    product_slug = serializers.CharField(source="product.slug", read_only=True)
    unit_price = serializers.DecimalField(
        source="product.price", max_digits=10, decimal_places=2, read_only=True
    )
    subtotal = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = CartItem
        fields = (
            "id",
            "product_id",
            "product_name",
            "product_slug",
            "unit_price",
            "quantity",
            "subtotal",
        )


class CartItemAddSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1, default=1)

    def validate_product_id(self, value):
        try:
            product = Product.objects.select_related("category").get(
                pk=value, is_active=True, category__is_active=True
            )
        except Product.DoesNotExist as exc:
            raise serializers.ValidationError("Active product not found.") from exc
        self.context["product"] = product
        return value

    def validate(self, attrs):
        product = self.context["product"]
        cart = self.context["cart"]
        existing_qty = 0
        existing_item = CartItem.objects.filter(cart=cart, product=product).first()
        if existing_item:
            existing_qty = existing_item.quantity

        if existing_qty + attrs["quantity"] > product.stock:
            raise serializers.ValidationError(
                {"quantity": f"Only {product.stock} unit(s) available in stock."}
            )
        return attrs


class CartItemUpdateSerializer(serializers.Serializer):
    quantity = serializers.IntegerField(min_value=1)

    def validate_quantity(self, value):
        item = self.context["item"]
        if value > item.product.stock:
            raise serializers.ValidationError(
                f"Only {item.product.stock} unit(s) available in stock."
            )
        return value


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total_amount = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    total_items = serializers.IntegerField(read_only=True)

    class Meta:
        model = Cart
        fields = ("id", "items", "total_items", "total_amount", "updated_at")
