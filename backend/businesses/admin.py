from django.contrib import admin

from .models import Business, Membership


class BusinessAdmin(admin.ModelAdmin):
    list_display = ("name", "time_zone")
    search_fields = ("name", "time_zone")
    ordering = ("name",)


class MembershipAdmin(admin.ModelAdmin):
    list_display = ("user", "business", "role")
    search_fields = ("user__email", "business__name", "role")
    ordering = ("business__name",)
    list_filter = ("role",)


admin.site.register(Business, BusinessAdmin)
admin.site.register(Membership, MembershipAdmin)
