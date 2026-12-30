from rest_framework import serializers

from .models import Business, Membership


class BusinessSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = Business
        fields = ("id", "name")


class MembershipSerializer(serializers.ModelSerializer):
    business = BusinessSummarySerializer(read_only=True)

    class Meta:
        model = Membership
        fields = ("id", "role", "business")
