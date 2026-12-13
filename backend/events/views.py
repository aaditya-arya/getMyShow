"""JWT-protected event inventory and search APIs."""

from django.db import transaction
from django.db.models.deletion import ProtectedError
from django.utils import timezone
from rest_framework import mixins, serializers, viewsets
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.response import Response

from .models import Event
from .serializers import MAX_SEATS, AddSeatsSerializer, EventSearchSerializer, EventSerializer


class EventViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = EventSerializer

    def get_permissions(self):
        permission = IsAuthenticated if self.action in ("list", "search") else IsAdminUser
        return [permission()]

    def get_queryset(self):
        queryset = Event.objects.all()
        if self.action in ("list", "search"):
            queryset = queryset.filter(date_time__gt=timezone.now())
        elif self.action in ("update", "destroy", "add_seats"):
            queryset = queryset.select_for_update()
        return queryset

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)

    @transaction.atomic
    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response({"detail": "Events with booking history cannot be deleted."}, status=409)

    def search(self, request):
        filters = EventSearchSerializer(data=request.query_params)
        filters.is_valid(raise_exception=True)
        lookups = {
            "name": "name__icontains",
            "venue": "venue__icontains",
            "category": "category__iexact",
            "date_from": "date_time__date__gte",
            "date_to": "date_time__date__lte",
            "min_price": "ticket_price__gte",
            "max_price": "ticket_price__lte",
        }
        queryset = self.get_queryset().filter(**{
            lookups[key]: value for key, value in filters.validated_data.items()
        })
        return Response(self.get_serializer(queryset, many=True).data)

    def manage(self, request):
        return Response(self.get_serializer(self.get_queryset(), many=True).data)

    @transaction.atomic
    def add_seats(self, request, pk=None):
        event = self.get_object()
        serializer = AddSeatsSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        total_seats = event.available_seats + serializer.validated_data["seats"]
        if total_seats > MAX_SEATS:
            raise serializers.ValidationError({"seats": "Total available seats exceed the supported limit."})
        event.available_seats = total_seats
        event.save(update_fields=["available_seats"])
        return Response(self.get_serializer(event).data)
