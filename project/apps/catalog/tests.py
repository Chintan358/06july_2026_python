from decimal import Decimal
from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Category, Product


class CatalogAPITests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            username="admin", password="StrongPassword!123", is_staff=True
        )
        self.customer = User.objects.create_user(
            username="customer", password="StrongPassword!123", is_staff=False
        )
        self.category = Category.objects.create(name="Electronics", description="Gadgets")
        self.product = Product.objects.create(
            category=self.category,
            name="Wireless Mouse",
            sku="MOUSE-001",
            price=Decimal("799.00"),
            stock=15,
        )

    def test_public_can_list_and_filter_products(self):
        url = reverse("product-list")
        res = self.client.get(url)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 1)

        # Search filter
        res_search = self.client.get(url, {"search": "Mouse"})
        self.assertEqual(res_search.data["count"], 1)

        # Price range filter
        res_price = self.client.get(url, {"min_price": "1000"})
        self.assertEqual(res_price.data["count"], 0)

    def test_only_admin_can_create_category_or_product(self):
        cat_url = reverse("category-list")
        prod_url = reverse("product-list")

        # Customer forbidden
        self.client.force_authenticate(user=self.customer)
        self.assertEqual(
            self.client.post(cat_url, {"name": "Books"}, format="json").status_code,
            status.HTTP_403_FORBIDDEN,
        )

        # Admin allowed
        self.client.force_authenticate(user=self.admin)
        res_cat = self.client.post(cat_url, {"name": "Books"}, format="json")
        self.assertEqual(res_cat.status_code, status.HTTP_201_CREATED)

        res_prod = self.client.post(
            prod_url,
            {
                "category": res_cat.data["id"],
                "name": "Clean Code",
                "sku": "BOOK-001",
                "price": "499.00",
                "stock": 10,
            },
            format="json",
        )
        self.assertEqual(res_prod.status_code, status.HTTP_201_CREATED)
