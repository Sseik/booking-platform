from datetime import time
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase

from .models import Business, Membership, Service, WorkingHours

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
        membership = Membership(user=self.user, business=self.business, role="unknown")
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


class ServiceTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.business = Business.objects.create(name="Name 1", time_zone="Europe/Kyiv")
        cls.other_business = Business.objects.create(
            name="Name 2", time_zone="Europe/Kyiv"
        )

    def test_duration_positive(self):
        for d in [0, -5]:
            with (
                self.subTest(d=d),
                self.assertRaisesMessage(IntegrityError, "services_duration_positive"),
                transaction.atomic(),
            ):
                Service.objects.create(
                    business=self.business,
                    name="Name",
                    duration_minutes=d,
                    price=Decimal("10.00"),
                )

    def test_price_not_negative(self):
        for p in ["-0.01", "-5.00"]:
            with (
                self.subTest(p=p),
                self.assertRaisesMessage(IntegrityError, "services_price_not_negative"),
                transaction.atomic(),
            ):
                Service.objects.create(
                    business=self.business,
                    name="Name",
                    duration_minutes=10,
                    price=Decimal(p),
                )

    def test_price_zero(self):
        service = Service.objects.create(
            business=self.business,
            name="Name",
            duration_minutes=10,
            price=Decimal("0.00"),
        )
        service.refresh_from_db()
        self.assertEqual(service.price, Decimal("0.00"))

    def test_unique_name_business(self):
        Service.objects.create(
            business=self.business,
            name="Name",
            duration_minutes=10,
            price=Decimal("0.00"),
        )
        with self.assertRaisesMessage(IntegrityError, "services_unique_name_business"):
            Service.objects.create(
                business=self.business,
                name="Name",
                duration_minutes=10,
                price=Decimal("0.00"),
            )

    def test_same_name_two_businesses(self):
        Service.objects.create(
            business=self.business,
            name="Name",
            duration_minutes=10,
            price=Decimal("0.00"),
        )
        Service.objects.create(
            business=self.other_business,
            name="Name",
            duration_minutes=10,
            price=Decimal("0.00"),
        )
        self.assertEqual(Service.objects.filter(name="Name").count(), 2)


class WorkingHoursTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = User.objects.create_user(email="a@example.com", password="password")
        business = Business.objects.create(name="Name 1", time_zone="Europe/Kyiv")
        cls.membership = Membership.objects.create(
            user=user, business=business, role=Membership.Role.OWNER
        )

    def test_unique_shift(self):
        WorkingHours.objects.create(
            membership=self.membership,
            weekday=WorkingHours.Weekday.FRIDAY,
            shift_start=time(10, 0),
            shift_end=time(18, 0),
        )
        with self.assertRaisesMessage(IntegrityError, "working_hours_unique_shift"):
            WorkingHours.objects.create(
                membership=self.membership,
                weekday=WorkingHours.Weekday.FRIDAY,
                shift_start=time(10, 0),
                shift_end=time(18, 0),
            )

    def test_two_shifts_one_day(self):
        WorkingHours.objects.create(
            membership=self.membership,
            weekday=WorkingHours.Weekday.FRIDAY,
            shift_start=time(0, 0),
            shift_end=time(4, 0),
        )
        WorkingHours.objects.create(
            membership=self.membership,
            weekday=WorkingHours.Weekday.FRIDAY,
            shift_start=time(20, 0),
            shift_end=time(23, 59, 59, 59),  # can't set 24:00
        )
        self.assertEqual(self.membership.working_hours.count(), 2)

    def test_same_shift_another_day(self):
        WorkingHours.objects.create(
            membership=self.membership,
            weekday=WorkingHours.Weekday.FRIDAY,
            shift_start=time(10, 0),
            shift_end=time(18, 0),
        )
        WorkingHours.objects.create(
            membership=self.membership,
            weekday=WorkingHours.Weekday.THURSDAY,
            shift_start=time(10, 0),
            shift_end=time(18, 0),
        )
        self.assertEqual(self.membership.working_hours.count(), 2)

    def test_shift_end_after_start(self):
        for st in [time(18, 0), time(19, 0)]:
            with (
                self.subTest(st=st),
                self.assertRaisesMessage(
                    IntegrityError, "working_hours_end_after_start"
                ),
                transaction.atomic(),
            ):
                WorkingHours.objects.create(
                    membership=self.membership,
                    weekday=WorkingHours.Weekday.FRIDAY,
                    shift_start=st,
                    shift_end=time(18, 0),
                )

    def test_invalid_weekday(self):
        with self.assertRaises(ValidationError) as context:
            shift = WorkingHours(
                membership=self.membership,
                weekday=7,
                shift_start=time(10, 0),
                shift_end=time(18, 0),
            )
            shift.full_clean()
        self.assertIn("weekday", context.exception.message_dict)
