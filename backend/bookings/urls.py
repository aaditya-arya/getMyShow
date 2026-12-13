from django.urls import path

from .views import BookTicketsView, MyBookingsView

urlpatterns = [
    path("events/<int:pk>/book", BookTicketsView.as_view(), name="book-tickets"),
    path("bookings/me", MyBookingsView.as_view(), name="my-bookings"),
]
