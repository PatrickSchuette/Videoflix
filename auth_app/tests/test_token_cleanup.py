from datetime import timedelta
from unittest.mock import MagicMock, patch

from django.core.cache import cache
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase
from rest_framework_simplejwt.token_blacklist.models import OutstandingToken

from auth_app.api.utils import flush_expired_tokens

from .helpers import TEST_EMAIL, TEST_PASSWORD, create_user


class TokenCleanupTests(APITestCase):
    """Tests for the automatic cleanup of expired JWT tokens."""

    def setUp(self) -> None:
        """Create an active user and remove the cleanup lock from the cache."""
        self.user = create_user()
        self.login_data = {"email": TEST_EMAIL, "password": TEST_PASSWORD}
        cache.clear()

    def create_outstanding_token(self, jti: str, expires_at: timezone.datetime) -> OutstandingToken:
        """Store a refresh token entry with the given expiry date in the database."""
        return OutstandingToken.objects.create(
            user=self.user, jti=jti, token="token", created_at=timezone.now(), expires_at=expires_at
        )

    def test_expired_tokens_are_deleted(self) -> None:
        """The cleanup job removes expired tokens and keeps valid ones."""
        self.create_outstanding_token(
            "expired", timezone.now() - timedelta(days=1))
        self.create_outstanding_token(
            "valid", timezone.now() + timedelta(days=1))
        flush_expired_tokens()
        remaining = OutstandingToken.objects.values_list("jti", flat=True)
        self.assertEqual(list(remaining), ["valid"])

    @patch("auth_app.api.utils.django_rq.enqueue")
    def test_login_queues_cleanup_only_once_per_day(self, mock_enqueue: MagicMock) -> None:
        """Several logins on the same day start the cleanup job only once."""
        for _ in range(3):
            self.client.post(reverse("login"), self.login_data, format="json")
        mock_enqueue.assert_called_once_with(flush_expired_tokens)

    @patch("auth_app.api.utils.django_rq.enqueue")
    def test_cleanup_is_queued_again_after_lock_expired(self, mock_enqueue: MagicMock) -> None:
        """Once the 24-hour lock is gone, the next login queues the cleanup again."""
        self.client.post(reverse("login"), self.login_data, format="json")
        cache.clear()
        self.client.post(reverse("login"), self.login_data, format="json")
        self.assertEqual(mock_enqueue.call_count, 2)
