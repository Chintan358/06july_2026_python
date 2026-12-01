from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Address


class AccountsAPITests(APITestCase):
    def setUp(self):
        self.register_url = reverse("auth-register")
        self.login_url = reverse("auth-login")
        self.refresh_url = reverse("auth-token-refresh")
        self.logout_url = reverse("auth-logout")
        self.profile_url = reverse("auth-profile")
        self.address_list_url = reverse("address-list")

        self.user_data = {
            "username": "alice",
            "email": "alice@example.com",
            "password": "StrongPassword!123",
            "password_confirm": "StrongPassword!123",
            "first_name": "Alice",
            "last_name": "Smith",
        }

    def test_register_success_and_duplicate_rejected(self):
        res = self.client.post(self.register_url, self.user_data, format="json")
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.count(), 1)
        self.assertEqual(res.data["username"], "alice")

        # Duplicate email
        dup = {**self.user_data, "username": "alice2"}
        res_dup = self.client.post(self.register_url, dup, format="json")
        self.assertEqual(res_dup.status_code, status.HTTP_400_BAD_REQUEST)

    def test_jwt_login_refresh_and_logout(self):
        self.client.post(self.register_url, self.user_data, format="json")

        login_res = self.client.post(
            self.login_url,
            {"username": "alice", "password": "StrongPassword!123"},
            format="json",
        )
        self.assertEqual(login_res.status_code, status.HTTP_200_OK)
        access = login_res.data["access"]
        refresh = login_res.data["refresh"]

        # Refresh token
        refresh_res = self.client.post(self.refresh_url, {"refresh": refresh}, format="json")
        self.assertEqual(refresh_res.status_code, status.HTTP_200_OK)
        new_refresh = refresh_res.data["refresh"]

        # Logout (blacklist new_refresh)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
        logout_res = self.client.post(self.logout_url, {"refresh": new_refresh}, format="json")
        self.assertEqual(logout_res.status_code, status.HTTP_200_OK)

        # Blacklisted token should fail
        fail_refresh = self.client.post(self.refresh_url, {"refresh": new_refresh}, format="json")
        self.assertEqual(fail_refresh.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_profile_retrieve_and_update(self):
        self.client.post(self.register_url, self.user_data, format="json")
        # Unauthenticated
        self.assertEqual(self.client.get(self.profile_url).status_code, status.HTTP_401_UNAUTHORIZED)

        login_res = self.client.post(
            self.login_url,
            {"username": "alice", "password": "StrongPassword!123"},
            format="json",
        )
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {login_res.data['access']}")

        get_res = self.client.get(self.profile_url)
        self.assertEqual(get_res.status_code, status.HTTP_200_OK)
        self.assertEqual(get_res.data["email"], "alice@example.com")

        patch_res = self.client.patch(self.profile_url, {"first_name": "Alicia"}, format="json")
        self.assertEqual(patch_res.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_res.data["first_name"], "Alicia")

    def test_address_crud_and_isolation(self):
        user1 = User.objects.create_user(username="u1", email="u1@example.com", password="StrongPassword!123")
        user2 = User.objects.create_user(username="u2", email="u2@example.com", password="StrongPassword!123")

        self.client.force_authenticate(user=user1)
        payload = {
            "full_name": "User One",
            "phone": "9876543210",
            "address_line_1": "123 MG Road",
            "city": "Bengaluru",
            "state": "Karnataka",
            "postal_code": "560001",
            "is_default": True,
        }
        res1 = self.client.post(self.address_list_url, payload, format="json")
        self.assertEqual(res1.status_code, status.HTTP_201_CREATED)
        addr1_id = res1.data["id"]

        # Second default address unsets first
        res2 = self.client.post(
            self.address_list_url,
            {**payload, "address_line_1": "456 Park St", "is_default": True},
            format="json",
        )
        self.assertEqual(res2.status_code, status.HTTP_201_CREATED)
        self.assertFalse(Address.objects.get(pk=addr1_id).is_default)

        # User 2 cannot access User 1's address
        self.client.force_authenticate(user=user2)
        detail_url = reverse("address-detail", kwargs={"pk": addr1_id})
        self.assertEqual(self.client.get(detail_url).status_code, status.HTTP_404_NOT_FOUND)
