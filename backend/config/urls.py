"""API routes for implemented modules."""

from django.urls import include, path

from accounts.views import LoginView, RegisterView

urlpatterns = [
    path("api/auth/register", RegisterView.as_view(), name="register"),
    path("api/auth/login", LoginView.as_view(), name="login"),
    path("api/", include("events.urls")),
    path("api/", include("bookings.urls")),
]
