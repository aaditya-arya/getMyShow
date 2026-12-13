"""Public registration and login endpoints."""

from rest_framework.generics import CreateAPIView
from rest_framework.permissions import AllowAny
from rest_framework.renderers import JSONRenderer
from rest_framework_simplejwt.views import TokenViewBase

from .serializers import LoginSerializer, RegistrationSerializer


class RegisterView(CreateAPIView):
    serializer_class = RegistrationSerializer
    permission_classes = [AllowAny]
    authentication_classes = []
    renderer_classes = [JSONRenderer]


class LoginView(TokenViewBase):
    serializer_class = LoginSerializer
    renderer_classes = [JSONRenderer]
