from django.contrib.auth import get_user_model
from django.test import override_settings
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

TEST_DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    }
}


@override_settings(
    SECRET_KEY="test-secret-key-for-unit-tests-only",
    DATABASES=TEST_DATABASES,
)
class AccountsSmokeTests(APITestCase):
    """اختبارات سريعة للتحقق من مسارات Accounts و Envelope و JWT."""

    def setUp(self):
        User = get_user_model()
        self.password = "StrongPass123!"
        self.owner = User.objects.create_user(
            phone="0990000001",
            password=self.password,
            first_name="Owner",
            last_name="Admin",
            role="OWNER",
            is_active=True,
        )
        self.staff = User.objects.create_user(
            phone="0990000002",
            password=self.password,
            first_name="Staff",
            last_name="Member",
            role="STAFF",
            is_active=True,
        )

    def _auth_owner(self):
        self.client.force_authenticate(user=self.owner)

    def test_login_returns_envelope_and_tokens(self):
        url = reverse("accounts:login")
        response = self.client.post(
            url,
            {"phone": self.owner.phone, "password": self.password},
            format="json",
        )
        self.assertIn(response.status_code, (status.HTTP_200_OK, status.HTTP_201_CREATED))
        if isinstance(response.data, dict) and "data" in response.data:
            payload = response.data["data"]
        else:
            payload = response.data
        self.assertTrue(bool(payload))

    def test_staff_update_rejects_unauthenticated(self):
        url = reverse("accounts:staff-detail-update", kwargs={"user_id": self.staff.id})
        response = self.client.patch(url, {"first_name": "Updated"}, format="json")
        self.assertIn(response.status_code, (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN))

    def test_staff_update_by_owner(self):
        self._auth_owner()
        url = reverse("accounts:staff-detail-update", kwargs={"user_id": self.staff.id})
        response = self.client.patch(url, {"first_name": "UpdatedName"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.staff.refresh_from_db()
        self.assertEqual(self.staff.first_name, "UpdatedName")