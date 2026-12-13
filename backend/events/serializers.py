"""Validate event writes, seat increments and search parameters."""

from rest_framework import serializers

from .models import Event

MAX_SEATS = 2147483647  # PostgreSQL's positive integer field upper bound.


class SeatIntegerField(serializers.IntegerField):
    def to_internal_value(self, data):
        # JSON booleans and fractional numbers are not seat quantities.
        if type(data) is not int:
            self.fail("invalid")
        return super().to_internal_value(data)


class EventSerializer(serializers.ModelSerializer):
    available_seats = SeatIntegerField(min_value=0, max_value=MAX_SEATS)

    class Meta:
        model = Event
        fields = [
            "id", "event_code", "name", "venue", "category",
            "date_time", "ticket_price", "available_seats",
        ]
        read_only_fields = ["id"]


class AddSeatsSerializer(serializers.Serializer):
    seats = SeatIntegerField(min_value=1, max_value=MAX_SEATS)


class EventSearchSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=200, required=False)
    venue = serializers.CharField(max_length=200, required=False)
    category = serializers.CharField(max_length=100, required=False)
    date_from = serializers.DateField(required=False)
    date_to = serializers.DateField(required=False)
    min_price = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=0, required=False)
    max_price = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=0, required=False)

    def validate(self, attrs):
        if "date_from" in attrs and "date_to" in attrs and attrs["date_from"] > attrs["date_to"]:
            raise serializers.ValidationError({"date_to": "Must be on or after date_from."})
        if "min_price" in attrs and "max_price" in attrs and attrs["min_price"] > attrs["max_price"]:
            raise serializers.ValidationError({"max_price": "Must be greater than or equal to min_price."})
        return attrs
