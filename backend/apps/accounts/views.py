from rest_framework.generics import RetrieveAPIView
from rest_framework.throttling import AnonRateThrottle
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from apps.common.access import AdminOnly
from apps.common.views import ConfigViewSet
from .models import Company, User
from .serializers import CompanySerializer, MeSerializer, UserSerializer


class LoginThrottle(AnonRateThrottle):
    scope = "login"


class LoginView(TokenObtainPairView):
    throttle_classes = [LoginThrottle]


class RefreshView(TokenRefreshView):
    throttle_classes = [LoginThrottle]


class MeView(RetrieveAPIView):
    serializer_class = MeSerializer

    def get_object(self):
        return self.request.user


class UserViewSet(ConfigViewSet):
    queryset = User.objects.order_by("id")
    serializer_class = UserSerializer
    permission_classes = [AdminOnly]


class CompanyViewSet(ConfigViewSet):
    queryset = Company.objects.order_by("id")
    serializer_class = CompanySerializer
    permission_classes = [AdminOnly]
