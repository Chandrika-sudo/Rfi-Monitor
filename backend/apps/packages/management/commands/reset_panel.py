from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction
from apps.accounts.models import User
from apps.audit.services import record, snapshot
from apps.packages.demo.scenarios import seed_panel, seed_plans
from apps.packages.demo.setup import setup_package
from apps.packages.demo.archival import archive_packages
from apps.packages.models import DemoState, Layer, Package


class Command(BaseCommand):
    help = "Archive previous panel packages and create one active demonstration, retaining all history."

    @transaction.atomic
    def handle(self, *args, **options):
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_advisory_xact_lock(784101)")
        state = DemoState.objects.select_for_update().filter(name="panel").first()
        if state is None:
            raise CommandError("Run seed_demo before reset_panel.")
        names = ["admin", "manager", "contractor", "engineer1", "engineer2", "contractor2"]
        accounts = {name: User.objects.get(username=name) for name in names}
        archive_packages(accounts["admin"], "PANEL")
        index = 1
        while Package.objects.filter(code=f"PKG-PANEL-{index}").exists():
            index += 1
        package = setup_package(f"PKG-PANEL-{index}", accounts, kind="PANEL")
        layers = list(Layer.objects.all())
        seed_panel(accounts, package, layers)
        seed_plans(accounts, [package], layers)
        before = snapshot(state)
        state.package = package
        state.save()
        record(accounts["admin"], "reset_panel", state, before, package)
        self.stdout.write(self.style.SUCCESS(f"Active panel package: {package.code} (id={package.id})."))
