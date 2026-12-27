from django.contrib.auth import authenticate
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.test import TestCase

from .models import User


class UserManagerTests(TestCase):
    def test_create_hashes_password(self) -> None:
        user = User.objects.create_user("a@a", "password")

        self.assertNotEqual(user.password, "password")
        self.assertTrue(user.check_password("password"))

    def test_create_lowers_email(self) -> None:
        user = User.objects.create_user("A@a", "password")

        self.assertEqual(user.email, "a@a")

    def test_create_rejects_duplicate_email(self) -> None:
        User.objects.create_user("a@a", "password")
        with self.assertRaises(IntegrityError):
            User.objects.create_user("A@a", "password")

    def test_login_with_different_capitals(self) -> None:
        result = User.objects.create_user("a@a", "password")
        user = authenticate(username="A@a", password="password")
        self.assertEqual(result, user)

    def test_create_requires_email(self) -> None:
        with self.assertRaises(ValueError):
            User.objects.create_user("", "password")

    def test_create_super_rejects_disabled_flags(self):
        for extra_fields in ({"is_staff": False}, {"is_superuser": False}):
            with self.subTest(extra_fields=extra_fields), self.assertRaises(ValueError):
                User.objects.create_superuser("a@a", "password", **extra_fields)

    def test_create_super_successful(self):
        superuser: User = User.objects.create_superuser("a@a", "password")
        self.assertTrue(superuser.is_staff)
        self.assertTrue(superuser.is_superuser)

    def test_full_clean_lowercases_email(self):
        user = User(email="A@Example.com")
        user.set_password("password")
        user.full_clean()
        self.assertEqual(user.email, "a@example.com")

    def test_update_email_to_uppercase_raises_error(self):
        User.objects.create_user(email="a@a", password="password")
        with self.assertRaises(IntegrityError):
            User.objects.filter(email="a@a").update(email="A@a")

    def test_create_capital_duplicate(self):
        User.objects.create_user(email="a@example.com", password="password")
        user = User(email="A@Example.com")
        user.set_password("password")
        with self.assertRaises(ValidationError) as context:
            user.full_clean()
        self.assertIn("email", context.exception.message_dict)
