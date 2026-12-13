from django.conf import settings
from django.db import models


class Booking(models.Model):
    class Status(models.TextChoices):
        CONFIRMED = "confirmed", "Confirmed"
        CANCELLED = "cancelled", "Cancelled"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="bookings")
    event = models.ForeignKey("events.Event", on_delete=models.PROTECT, related_name="bookings")
    tickets = models.PositiveIntegerField()
    total_price = models.DecimalField(max_digits=20, decimal_places=2)
    booked_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.CONFIRMED)

    class Meta:
        ordering = ["-booked_at", "-id"]
        constraints = [
            models.CheckConstraint(condition=models.Q(tickets__gte=1), name="booking_tickets_positive"),
            models.CheckConstraint(condition=models.Q(total_price__gte=0), name="booking_total_nonnegative"),
            models.CheckConstraint(condition=models.Q(status__in=["confirmed", "cancelled"]), name="booking_valid_status"),
        ]
