from django.contrib.auth import authenticate, login, logout
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from rest_framework import permissions, serializers, status
from rest_framework.generics import RetrieveAPIView
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import User
from .serializers import LoginSerializer, UserSerializer


class CurrentUserView(RetrieveAPIView):
    serializer_class = UserSerializer

    def get_object(self) -> User:
        assert self.request.user.is_authenticated  # for mypy
        user_pk = self.request.user.pk
        return User.objects.prefetch_related("memberships__business").get(pk=user_pk)


@method_decorator(ensure_csrf_cookie, name="dispatch")
class CsrfView(APIView):
    def get(self, request: Request) -> Response:
        return Response(status=status.HTTP_204_NO_CONTENT)

    permission_classes = (permissions.AllowAny,)


@method_decorator(csrf_protect, name="dispatch")
class LoginView(APIView):
    def post(self, request: Request) -> Response:
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        user = authenticate(request=request, **data)
        if user is None:
            raise serializers.ValidationError("Incorrect email or password.")
        login(request=request, user=user)
        return Response(status=status.HTTP_204_NO_CONTENT)

    permission_classes = (permissions.AllowAny,)


class LogoutView(APIView):
    def post(self, request: Request) -> Response:
        logout(request=request)
        return Response(status=status.HTTP_204_NO_CONTENT)
