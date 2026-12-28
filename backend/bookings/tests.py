from datetime import UTC, datetime
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from django.test import TestCase

from businesses.models import Business, Membership, Service

from .models import Booking

User = get_user_model()


class BookingTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = User.objects.create_user(email="staff@example.com", password="password")
        business = Business.objects.create(name="Business", time_zone="Europe/Kyiv")
        other_business = Business.objects.create(
            name="Business 2", time_zone="Europe/Kyiv"
        )
        cls.client_user = User.objects.create_user(
            email="client@example.com", password="password"
        )
        cls.service = Service.objects.create(
            business=business,
            name="Example",
            duration_minutes=10,
            price=Decimal("0.00"),
        )
        cls.other_business_service = Service.objects.create(
            business=other_business,
            name="Other Example",
            duration_minutes=10,
            price=Decimal("0.00"),
        )
        cls.staff = Membership.objects.create(
            user=user, business=business, role=Membership.Role.STAFF
        )

    def test_end_after_start(self):
        for end_hour in [11, 12]:
            with (
                self.subTest(end_hour=end_hour),
                self.assertRaisesMessage(IntegrityError, "bookings_end_after_start"),
                transaction.atomic(),
            ):
                Booking.objects.create(
                    client=self.client_user,
                    staff=self.staff,
                    service=self.service,
                    starts_at=datetime(2027, 1, 30, 12, tzinfo=UTC),
                    ends_at=datetime(2027, 1, 30, end_hour, tzinfo=UTC),
                )

    def test_service_from_another_business_fails(self):
        booking = Booking(
            service=self.other_business_service,
            staff=self.staff,
            client=self.client_user,
            starts_at=datetime(2027, 1, 30, 8, tzinfo=UTC),
            ends_at=datetime(2027, 1, 30, 16, tzinfo=UTC),
        )
        with self.assertRaisesMessage(
            ValidationError, "must belong to the same business."
        ):
            booking.full_clean()

    def test_delete_booked_service_fails(self):
        Booking.objects.create(
            service=self.service,
            staff=self.staff,
            client=self.client_user,
            starts_at=datetime(2027, 1, 30, 8, tzinfo=UTC),
            ends_at=datetime(2027, 1, 30, 16, tzinfo=UTC),
        )
        with self.assertRaises(ProtectedError):
            self.service.delete()

    def test_delete_client_with_booking_fails(self):
        Booking.objects.create(
            service=self.service,
            staff=self.staff,
            client=self.client_user,
            starts_at=datetime(2027, 1, 30, 8, tzinfo=UTC),
            ends_at=datetime(2027, 1, 30, 16, tzinfo=UTC),
        )
        with self.assertRaises(ProtectedError):
            self.client_user.delete()

    def test_booking_confirmed_default(self):
        booking = Booking.objects.create(
            service=self.service,
            staff=self.staff,
            client=self.client_user,
            starts_at=datetime(2027, 1, 30, 8, tzinfo=UTC),
            ends_at=datetime(2027, 1, 30, 16, tzinfo=UTC),
        )
        self.assertEqual(booking.status, Booking.Status.CONFIRMED)
