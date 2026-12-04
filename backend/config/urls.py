from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework.routers import DefaultRouter
from apps.accounts.views import CompanyViewSet, LoginView, MeView, RefreshView, UserViewSet
from apps.audit.views import AuditViewSet
from apps.packages.views import LayerViewSet, MembershipViewSet, PackageViewSet
from apps.packages.archive_views import ArchiveViewSet
from apps.progress.plan_views import PlanViewSet
from apps.progress.views import ProgressViewSet
from apps.rfi.views import RFIViewSet

router = DefaultRouter()
router.register("packages", PackageViewSet, basename="package")
router.register("layers", LayerViewSet, basename="layer")
router.register("users", UserViewSet, basename="user")
router.register("companies", CompanyViewSet, basename="company")
router.register("memberships", MembershipViewSet, basename="membership")
router.register("rfis", RFIViewSet, basename="rfi")
router.register("progress", ProgressViewSet, basename="progress")
router.register("plans", PlanViewSet, basename="plan")
router.register("audit", AuditViewSet, basename="audit")
router.register("archives", ArchiveViewSet, basename="archive")
urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/auth/login/", LoginView.as_view(), name="login"),
    path("api/v1/auth/refresh/", RefreshView.as_view(), name="refresh"),
    path("api/v1/auth/me/", MeView.as_view(), name="me"),
    path("api/v1/", include(router.urls)),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
]
