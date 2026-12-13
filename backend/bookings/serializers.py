from rest_framework import serializers

from events.serializers import MAX_SEATS, EventSerializer, SeatIntegerField
from .models import Booking


class BookTicketsSerializer(serializers.Serializer):
    tickets = SeatIntegerField(min_value=1, max_value=MAX_SEATS)


class BookingSerializer(serializers.ModelSerializer):
    event = EventSerializer(read_only=True)

    class Meta:
        model = Booking
        fields = ["id", "user", "event", "tickets", "total_price", "booked_at", "status"]
        read_only_fields = fields
