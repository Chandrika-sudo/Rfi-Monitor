from django.conf import settings
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import BasePermission, SAFE_METHODS
from apps.packages.models import Package


def require_role(user, *roles):
    if not user.is_active or user.role not in roles:
        raise PermissionDenied("Your role cannot perform this action.")


def visible_packages(user):
    packages = Package.objects.filter(archived_at__isnull=True)
    if not settings.E2E_WORKSPACE:
        packages = packages.exclude(kind="TEST")
    return packages if user.role == "ADMIN" else packages.filter(memberships__user=user)


def require_package(user, package):
    if package.archived_at is not None:
        raise PermissionDenied("Archived demonstration packages are read-only.")
    if not visible_packages(user).filter(pk=package.pk).exists():
        raise PermissionDenied("You are not assigned to this package.")


class AdminWrite(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            request.method in SAFE_METHODS or request.user.role == "ADMIN")


class AdminOnly(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "ADMIN"
