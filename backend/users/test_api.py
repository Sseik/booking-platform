import pytest
from django.test import Client

from .models import User


@pytest.mark.django_db
def test_anonymous_request_fails(client: Client) -> None:
    res = client.get("/api/me/")
    assert res.status_code == 403


@pytest.mark.django_db
def test_logged_in_gets_own_info(client: Client) -> None:
    User.objects.create_user("a@example.com", "password")
    user = User.objects.create_user("b@example.com", "password")
    client.force_login(user=user)
    res = client.get("/api/me/")
    assert res.status_code == 200
    assert res.json()["email"] == user.email


@pytest.mark.django_db
def test_password_not_in_response(client: Client) -> None:
    user = User.objects.create_user("a@example.com", "password")
    client.force_login(user=user)
    res = client.get("/api/me/")
    assert "password" not in res.json()
