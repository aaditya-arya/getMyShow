from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics, serializers
from rest_framework.response import Response
from rest_framework.views import APIView

from events.models import Event
from .models import Booking
from .serializers import BookingSerializer, BookTicketsSerializer


class BookTicketsView(APIView):
    @transaction.atomic
    def post(self, request, pk):
        payload = BookTicketsSerializer(data=request.data)
        payload.is_valid(raise_exception=True)
        event = get_object_or_404(Event.objects.select_for_update(), pk=pk)
        tickets = payload.validated_data["tickets"]
        if event.date_time <= timezone.now():
            raise serializers.ValidationError({"event": "This event has already started."})
        if tickets > event.available_seats:
            raise serializers.ValidationError({"tickets": "Not enough seats available."})
        event.available_seats -= tickets
        event.save(update_fields=["available_seats"])
        booking = Booking.objects.create(
            user=request.user, event=event, tickets=tickets,
            total_price=event.ticket_price * tickets,
        )
        return Response(BookingSerializer(booking).data, status=201)


class MyBookingsView(generics.ListAPIView):
    serializer_class = BookingSerializer

    def get_queryset(self):
        return Booking.objects.filter(user=self.request.user).select_related("event")
