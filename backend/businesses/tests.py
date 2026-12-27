from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.test import TestCase

from .models import Business, Membership

User = get_user_model()


class BusinessTests(TestCase):
    def test_set_valid_time_zone(self):
        business = Business(name="Name", time_zone="Europe/Kyiv")
        business.full_clean()
        self.assertEqual(business.time_zone, "Europe/Kyiv")

    def test_set_invalid_time_zone(self):
        business = Business(name="Name", time_zone="Merry/Christmas")
        with self.assertRaises(ValidationError) as context:
            business.full_clean()
        self.assertIn("time_zone", context.exception.message_dict)

    def test_str(self):
        business = Business(name="Name", time_zone="Europe/Kyiv")
        self.assertEqual(str(business), "Name")


class MembershipTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(email="a@example.com", password="password")
        cls.business = Business.objects.create(name="Name 1", time_zone="Europe/Kyiv")
        cls.other_business = Business.objects.create(
            name="Name 2", time_zone="Europe/Kyiv"
        )

    def test_user_can_join_multiple_businesses(self):
        Membership.objects.create(
            user=self.user, business=self.business, role=Membership.Role.OWNER
        )
        Membership.objects.create(
            user=self.user, business=self.other_business, role=Membership.Role.OWNER
        )
        self.assertEqual(self.user.memberships.count(), 2)

    def test_user_cannot_join_business_twice(self):
        Membership.objects.create(
            user=self.user, business=self.business, role=Membership.Role.OWNER
        )
        with self.assertRaises(IntegrityError):
            Membership.objects.create(
                user=self.user, business=self.business, role=Membership.Role.STAFF
            )

    def test_unknown_role_fails(self):
        membership = Membership(
            user=self.user, business=self.business, role="unknown"
        )
        with self.assertRaises(ValidationError) as context:
            membership.full_clean()
        self.assertIn("role", context.exception.message_dict)

    def test_delete_user_removes_only_membership(self):
        Membership.objects.create(
            user=self.user, business=self.business, role=Membership.Role.OWNER
        )
        user_id = self.user.pk
        self.user.delete()
        self.assertFalse(Membership.objects.filter(user_id=user_id).exists())
        self.assertTrue(Business.objects.filter(pk=self.business.pk).exists())

    def test_delete_business_removes_only_membership(self):
        Membership.objects.create(
            user=self.user, business=self.business, role=Membership.Role.OWNER
        )
        business_id = self.business.pk
        self.business.delete()
        self.assertFalse(Membership.objects.filter(business_id=business_id).exists())
        self.assertTrue(User.objects.filter(pk=self.user.pk).exists())
