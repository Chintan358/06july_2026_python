from decimal import Decimal
from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.accounts.models import Address
from apps.cart.models import Cart, CartItem
from apps.catalog.models import Category, Product
from .models import Order


class OrderAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="buyer", password="StrongPassword!123")
        self.address = Address.objects.create(
            user=self.user,
            full_name="Buyer",
            phone="9999999999",
            address_line_1="101 Main St",
            city="Mumbai",
            state="MH",
            postal_code="400001",
        )
        self.category = Category.objects.create(name="Audio")
        self.product = Product.objects.create(
            category=self.category,
            name="Headphones",
            sku="HP-001",
            price=Decimal("1500.00"),
            stock=10,
        )
        self.cart = Cart.objects.create(user=self.user)
        CartItem.objects.create(cart=self.cart, product=self.product, quantity=2)

    def test_place_order_deducts_stock_and_clears_cart_and_cancel_restores_stock(self):
        self.client.force_authenticate(user=self.user)
        url = reverse("order-list-create")

        res = self.client.post(url, {"address_id": self.address.id}, format="json")
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Decimal(res.data["total_amount"]), Decimal("3000.00"))
        self.assertEqual(res.data["status"], Order.Status.PENDING)

        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 8)
        self.assertEqual(self.cart.items.count(), 0)

        # Cancel order restores stock
        cancel_url = reverse("order-cancel", kwargs={"pk": res.data["id"]})
        cancel_res = self.client.post(cancel_url)
        self.assertEqual(cancel_res.status_code, status.HTTP_200_OK)
        self.assertEqual(cancel_res.data["status"], Order.Status.CANCELLED)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 10)
