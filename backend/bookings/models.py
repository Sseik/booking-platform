from typing import ClassVar

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from businesses.models import Membership, Service


class Booking(models.Model):
    class Status(models.TextChoices):
        CANCELLED = "cancelled"
        CONFIRMED = "confirmed"

    service = models.ForeignKey(
        Service, related_name="bookings", on_delete=models.PROTECT
    )
    client = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="bookings"
    )
    staff = models.ForeignKey(
        Membership, on_delete=models.PROTECT, related_name="bookings"
    )
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    status = models.CharField(max_length=16, choices=Status, default=Status.CONFIRMED)

    class Meta:
        constraints: ClassVar = [
            models.CheckConstraint(
                condition=models.Q(starts_at__lt=models.F("ends_at")),
                name="bookings_end_after_start",
                violation_error_message="Booking must end after it starts.",
            )
        ]

    def __str__(self) -> str:
        return f"{self.service} – {self.starts_at:%Y-%m-%d %H:%M}"

    def clean(self) -> None:
        if (
            self.service_id
            and self.staff_id
            and self.staff.business != self.service.business
        ):
            raise ValidationError("Service and staff must belong to the same business.")
