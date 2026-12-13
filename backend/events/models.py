"""Event inventory managed by staff users."""

from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models


class Event(models.Model):
    event_code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=200)
    venue = models.CharField(max_length=200)
    category = models.CharField(max_length=100)
    date_time = models.DateTimeField()
    ticket_price = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal("0.00"))]
    )
    available_seats = models.PositiveIntegerField()

    class Meta:
        ordering = ["date_time", "id"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(ticket_price__gte=0),
                name="event_ticket_price_nonnegative",
            ),
        ]

    def __str__(self):
        return f"{self.event_code}: {self.name}"
