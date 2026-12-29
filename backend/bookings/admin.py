from django.contrib import admin

from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("service", "client", "staff", "starts_at", "ends_at", "status")
    search_fields = ("service__name", "client__email", "staff__user__email")
    ordering = ("-starts_at",)
    list_filter = ("status", "service__business")
    list_select_related = (
        "service__business",
        "client",
        "staff__user",
        "staff__business",
    )
