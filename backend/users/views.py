from rest_framework.generics import RetrieveAPIView

from .models import User
from .serializers import UserSerializer


class CurrentUserView(RetrieveAPIView):
    serializer_class = UserSerializer

    def get_object(self) -> User:
        assert self.request.user.is_authenticated  # for mypy
        user_pk = self.request.user.pk
        return User.objects.prefetch_related("memberships__business").get(pk=user_pk)
