import pytest
from django.test import Client
from pytest_django import DjangoAssertNumQueries

from businesses.models import Business, Membership

from .models import User


@pytest.fixture
def user(db: None) -> User:
    return User.objects.create_user("a@example.com", "password")


@pytest.fixture
def other_user(db: None) -> User:
    return User.objects.create_user("b@example.com", "password")


@pytest.fixture
def business(db: None) -> Business:
    return Business.objects.create(name="Salon", time_zone="Europe/Kyiv")


@pytest.fixture
def other_business(db: None) -> Business:
    return Business.objects.create(name="Clinic", time_zone="Europe/Kyiv")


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


def test_user_sees_own_memberships(
    client: Client, user: User, business: Business
) -> None:
    membership = Membership.objects.create(
        user=user, business=business, role=Membership.Role.OWNER
    )
    client.force_login(user)
    res = client.get("/api/me/")
    assert res.status_code == 200
    assert res.json()["memberships"] == [
        {
            "id": membership.pk,
            "role": "owner",
            "business": {"id": business.pk, "name": "Salon"},
        }
    ]


def test_user_does_not_see_other_memberships(
    client: Client, user: User, other_user: User, business: Business
) -> None:
    Membership.objects.create(
        user=other_user, business=business, role=Membership.Role.STAFF
    )
    client.force_login(user)
    res = client.get("/api/me/")
    assert res.status_code == 200
    assert res.json()["memberships"] == []


def test_number_of_queries(
    client: Client,
    user: User,
    business: Business,
    other_business: Business,
    django_assert_num_queries: DjangoAssertNumQueries,
) -> None:
    for b in (business, other_business):
        Membership.objects.create(user=user, business=b, role=Membership.Role.STAFF)
    client.force_login(user=user)
    with django_assert_num_queries(5):
        client.get("/api/me/")
