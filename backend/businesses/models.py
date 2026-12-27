from zoneinfo import available_timezones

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
