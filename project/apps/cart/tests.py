from decimal import Decimal
from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.catalog.models import Category, Product


class CartAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="buyer", password="StrongPassword!123")
        self.category = Category.objects.create(name="Accessories")
        self.product = Product.objects.create(
            category=self.category,
            name="USB-C Cable",
            sku="CABLE-001",
            price=Decimal("250.00"),
            stock=5,
        )
        self.cart_url = reverse("cart-detail")
        self.add_url = reverse("cart-item-add")
        self.clear_url = reverse("cart-clear")

    def test_cart_add_update_remove_and_clear(self):
        self.client.force_authenticate(user=self.user)

        # Add 2 units
        res = self.client.post(
            self.add_url, {"product_id": self.product.id, "quantity": 2}, format="json"
        )
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data["total_items"], 2)
        self.assertEqual(Decimal(res.data["total_amount"]), Decimal("500.00"))

        item_id = res.data["items"][0]["id"]

        # Exceeding stock fails
        fail_res = self.client.post(
            self.add_url, {"product_id": self.product.id, "quantity": 4}, format="json"
        )
        self.assertEqual(fail_res.status_code, status.HTTP_400_BAD_REQUEST)

        # Update quantity to 3
        item_url = reverse("cart-item-detail", kwargs={"item_id": item_id})
        patch_res = self.client.patch(item_url, {"quantity": 3}, format="json")
        self.assertEqual(patch_res.status_code, status.HTTP_200_OK)
        self.assertEqual(Decimal(patch_res.data["total_amount"]), Decimal("750.00"))

        # Clear cart
        clear_res = self.client.delete(self.clear_url)
        self.assertEqual(clear_res.status_code, status.HTTP_200_OK)
        self.assertEqual(clear_res.data["total_items"], 0)
