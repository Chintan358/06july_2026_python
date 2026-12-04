from rest_framework import serializers
from django.contrib.auth.models import User

from .models import (
    Address,
    Category,
    Product,
    Cart,
    CartItem,
    Order,
    OrderItem,
    Payment
)

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model=User
        fields = '__all__'
        
    def create(self, validated_data):
        password = validated_data.pop("password")
        
        user = User.objects.create_user(password=password,**validated_data)
        return user

# ==========================================
# 1. ADDRESS SERIALIZER
# ==========================================

class AddressSerializer(serializers.ModelSerializer):

    class Meta:
        model = Address
        fields = '__all__'
        read_only_fields = ['id', 'user', 'created_at']


# ==========================================
# 2. CATEGORY SERIALIZER
# ==========================================

class CategorySerializer(serializers.ModelSerializer):

    class Meta:
        model = Category
        fields = '__all__'
        read_only_fields = ['id', 'created_at']


# ==========================================
# 3. PRODUCT SERIALIZER
# ==========================================

class ProductSerializer(serializers.ModelSerializer):

    category_name = serializers.CharField(
        source='category.name',
        read_only=True
    )

    class Meta:
        model = Product
        fields = '__all__'
        read_only_fields = [
            'id',
            'created_at',
            'updated_at'
        ]


# ==========================================
# 4. CART SERIALIZER
# ==========================================

class CartSerializer(serializers.ModelSerializer):

    class Meta:
        model = Cart
        fields = '__all__'
        read_only_fields = [
            'id',
            'user',
            'created_at',
            'updated_at'
        ]


# ==========================================
# 5. CART ITEM SERIALIZER
# ==========================================

class CartItemSerializer(serializers.ModelSerializer):

    product_name = serializers.CharField(
        source='product.name',
        read_only=True
    )

    product_price = serializers.DecimalField(
        source='product.price',
        max_digits=10,
        decimal_places=2,
        read_only=True
    )

    class Meta:
        model = CartItem
        fields = '__all__'
        read_only_fields = ['id', 'created_at']


# ==========================================
# 6. ORDER SERIALIZER
# ==========================================

class OrderSerializer(serializers.ModelSerializer):

    order_items = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = '__all__'
        read_only_fields = [
            'id',
            'user',
            'order_number',
            'total_amount',
            'discount_amount',
            'shipping_charge',
            'final_amount',
            'payment_status',
            'created_at',
            'updated_at'
        ]

    def get_order_items(self, obj):
        return OrderItemSerializer(
            obj.items.all(),
            many=True
        ).data


# ==========================================
# 7. ORDER ITEM SERIALIZER
# ==========================================

class OrderItemSerializer(serializers.ModelSerializer):

    class Meta:
        model = OrderItem
        fields = '__all__'
        read_only_fields = ['id']


# ==========================================
# 8. PAYMENT SERIALIZER
# ==========================================

class PaymentSerializer(serializers.ModelSerializer):

    order_number = serializers.CharField(
        source='order.order_number',
        read_only=True
    )

    class Meta:
        model = Payment
        fields = '__all__'
        read_only_fields = [
            'id',
            'transaction_id',
            'payment_status',
            'payment_date',
            'created_at'
        ]
