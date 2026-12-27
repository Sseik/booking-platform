from django.contrib import admin

from .models import Business


class BusinessAdmin(admin.ModelAdmin):
    list_display = ("name", "time_zone")
    search_fields = ("name", "time_zone")
    ordering = ("name",)


admin.site.register(Business, BusinessAdmin)
