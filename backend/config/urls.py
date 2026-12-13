"""API routes for implemented modules."""

from django.urls import path

from accounts.views import RegisterView

urlpatterns = [
    path("api/auth/register", RegisterView.as_view(), name="register"),
]
