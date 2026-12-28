from typing import ClassVar
from zoneinfo import available_timezones

from django.conf import settings
from django.db import models


def get_zone_pairs() -> list[tuple[str, str]]:
    return [(zone, zone) for zone in sorted(available_timezones())]


class Business(models.Model):
    name = models.CharField(max_length=100)
    time_zone = models.CharField(max_length=64, choices=get_zone_pairs)

    class Meta:
        verbose_name_plural = "businesses"

    def __str__(self) -> str:
        return self.name


class Membership(models.Model):
    class Role(models.TextChoices):
        OWNER = "owner"
        STAFF = "staff"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="memberships"
    )
    business = models.ForeignKey(
        Business, on_delete=models.CASCADE, related_name="memberships"
    )
    role = models.CharField(max_length=32, choices=Role)

    class Meta:
        constraints: ClassVar = [
            models.UniqueConstraint(
                fields=["user", "business"], name="memberships_unique_user_business"
            )
        ]

    def __str__(self) -> str:
        return f"{self.user} – {self.business} ({self.role})"


class Service(models.Model):
    business = models.ForeignKey(
        Business, related_name="services", on_delete=models.CASCADE
    )
    name = models.CharField(max_length=100)
    duration_minutes = models.IntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        constraints: ClassVar = [
            models.UniqueConstraint(
                fields=["business", "name"], name="services_unique_name_business"
            ),
            models.CheckConstraint(
                condition=models.Q(duration_minutes__gt=0),
                name="services_duration_positive",
                violation_error_message="Duration must be greater than zero.",
            ),
            models.CheckConstraint(
                condition=models.Q(price__gte=0),
                name="services_price_not_negative",
                violation_error_message="Price cannot be negative.",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.name} ({self.business})"


class WorkingHours(models.Model):
    class Weekday(models.IntegerChoices):
        MONDAY = 0
        TUESDAY = 1
        WEDNESDAY = 2
        THURSDAY = 3
        FRIDAY = 4
        SATURDAY = 5
        SUNDAY = 6

    membership = models.ForeignKey(
        Membership, related_name="working_hours", on_delete=models.CASCADE
    )
    weekday = models.IntegerField(choices=Weekday)
    shift_start = models.TimeField()
    shift_end = models.TimeField()

    class Meta:
        verbose_name_plural = "working hours"
        constraints: ClassVar = [
            models.CheckConstraint(
                condition=models.Q(shift_start__lt=models.F("shift_end")),
                name="working_hours_end_after_start",
                violation_error_message="The shift must end after it starts",
            ),
            models.UniqueConstraint(
                fields=["membership", "weekday", "shift_start"],
                name="working_hours_unique_shift",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.membership}, {self.get_weekday_display()}: {self.shift_start:%H:%M} - {self.shift_end:%H:%M}"
