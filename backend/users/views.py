from django.contrib.auth.models import AnonymousUser
from rest_framework.generics import RetrieveAPIView

from .models import User
from .serializers import UserSerializer


class CurrentUserView(RetrieveAPIView):
    serializer_class = UserSerializer

    def get_object(self) -> User | AnonymousUser:
        return self.request.user
