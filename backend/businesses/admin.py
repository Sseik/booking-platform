from django.contrib import admin

from .models import Business, Membership, Service


class BusinessAdmin(admin.ModelAdmin):
    list_display = ("name", "time_zone")
    search_fields = ("name", "time_zone")
    ordering = ("name",)


class MembershipAdmin(admin.ModelAdmin):
    list_display = ("user", "business", "role")
    search_fields = ("user__email", "business__name", "role")
    ordering = ("business__name",)
    list_filter = ("role",)


class ServiceAdmin(admin.ModelAdmin):
    list_display = ("business", "name", "duration_minutes", "price")
    search_fields = ("business__name", "name")
    ordering = ("business__name", "name", "price")
    list_filter = ("business",)


admin.site.register(Business, BusinessAdmin)
admin.site.register(Membership, MembershipAdmin)
admin.site.register(Service, ServiceAdmin)
