from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction
from apps.accounts.models import User
from apps.packages.demo.archival import archive_packages
from apps.packages.demo.scenarios import seed_panel, seed_plans
from apps.packages.demo.setup import setup_package
from apps.packages.models import Layer, Package


class Command(BaseCommand):
    help = "Prepare two fresh TEST packages only inside the isolated E2E workspace."

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.E2E_WORKSPACE:
            raise CommandError("prepare_e2e requires the isolated E2E_WORKSPACE setting.")
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_advisory_xact_lock(784101)")
        names = ["admin", "manager", "contractor", "engineer1", "engineer2", "contractor2"]
        accounts = {name: User.objects.get(username=name) for name in names}
        layers = list(Layer.objects.all())
        if not Package.objects.filter(kind="TEST").exists():
            self.create_package(accounts, layers)
        archive_packages(accounts["admin"], "TEST")
        for _ in range(2):
            package = self.create_package(accounts, layers)
            self.stdout.write(f"Active test package: {package.code} (id={package.id}).")

    def create_package(self, accounts, layers):
        index = Package.objects.count() + 1
        while Package.objects.filter(code=f"E2E-{index}").exists():
            index += 1
        package = setup_package(f"E2E-{index}", accounts, kind="TEST")
        seed_panel(accounts, package, layers)
        seed_plans(accounts, [package], layers)
        return package
