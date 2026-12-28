from django.contrib import admin

from .models import Business, Membership, Service, WorkingHours


@admin.register(Business)
class BusinessAdmin(admin.ModelAdmin):
    list_display = ("name", "time_zone")
    search_fields = ("name", "time_zone")
    ordering = ("name",)


@admin.register(Membership)
class MembershipAdmin(admin.ModelAdmin):
    list_display = ("user", "business", "role")
    search_fields = ("user__email", "business__name", "role")
    ordering = ("business__name",)
    list_filter = ("role",)


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("business", "name", "duration_minutes", "price")
    search_fields = ("business__name", "name")
    ordering = ("business__name", "name", "price")
    list_filter = ("business",)


@admin.register(WorkingHours)
class WorkingHoursAdmin(admin.ModelAdmin):
    list_display = ("membership", "weekday", "shift_start", "shift_end")
    search_fields = ("membership__business__name", "membership__user__email")
    ordering = (
        "membership__business__name",
        "membership__user__email",
        "weekday",
        "shift_start",
        "shift_end",
    )
    list_filter = ("membership__business__name", "weekday")
