from typing import ClassVar
from zoneinfo import available_timezones

from django.conf import settings
from django.db import models


def get_zone_pairs():
    return [(zone, zone) for zone in sorted(available_timezones())]


class Business(models.Model):
    name = models.CharField(max_length=100)
    time_zone = models.CharField(max_length=64, choices=get_zone_pairs)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "businesses"


class Membership(models.Model):
    class Role(models.TextChoices):
        OWNER = "owner", "Owner"
        STAFF = "staff", "Staff"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="memberships"
    )
    business = models.ForeignKey(
        Business, on_delete=models.CASCADE, related_name="memberships"
    )
    role = models.CharField(max_length=32, choices=Role)
    
    def __str__(self):
        return f"{self.user} – {self.business} ({self.role})"

    class Meta:
        constraints: ClassVar = [
            models.UniqueConstraint(
                fields=["user", "business"], name="membership_unique_user_business"
            )
        ]
