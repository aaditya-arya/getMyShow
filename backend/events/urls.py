from django.urls import path

from .views import EventViewSet

urlpatterns = [
    path("events", EventViewSet.as_view({"get": "list", "post": "create"}), name="event-list"),
    path("events/search", EventViewSet.as_view({"get": "search"}), name="event-search"),
    path("events/manage", EventViewSet.as_view({"get": "manage"}), name="event-manage"),
    path("events/<int:pk>", EventViewSet.as_view({"put": "update", "delete": "destroy"}), name="event-detail"),
    path("events/<int:pk>/add-seats", EventViewSet.as_view({"post": "add_seats"}), name="event-add-seats"),
]
