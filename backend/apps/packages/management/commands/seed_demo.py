import os
from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction
from apps.audit.services import record
from apps.packages.demo.scenarios import seed_panel, seed_plans, seed_rfi
from apps.packages.demo.setup import setup_accounts, setup_layers, setup_package
from apps.packages.models import DemoState


class Command(BaseCommand):
    help = "Load demonstration data once, using the normal workflow services."

    @transaction.atomic
    def handle(self, *args, **options):
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_advisory_xact_lock(784101)")
        if DemoState.objects.filter(name="initial").exists():
            self.stdout.write("Demo data already loaded; existing data retained.")
            return
        if len(os.environ.get("DEMO_PASSWORD", "")) < 12:
            raise CommandError("Set DEMO_PASSWORD to at least 12 characters.")
        accounts = setup_accounts()
        layers = setup_layers()
        packages = [setup_package(f"PKG-{index}", accounts) for index in range(1, 4)]
        seed_panel(accounts, packages[0], layers)
        seed_rfi(accounts, packages[1], layers[0], 0, 500, "SCHEDULED", 3)
        seed_rfi(accounts, packages[1], layers[0], 1000, 1500, "SUBMITTED", 3)
        seed_rfi(accounts, packages[1], layers[0], 2000, 2500, "DRAFT", 0)
        seed_rfi(accounts, packages[2], layers[0], 0, 500, "REJECTED", 2)
        seed_rfi(accounts, packages[2], layers[0], 1000, 1500, "PARTLY_APPROVED", 2)
        seed_plans(accounts, packages, layers)
        for name in ("initial", "panel"):
            state = DemoState.objects.create(name=name, package=packages[0])
            record(accounts["admin"], "seed_complete", state, package=packages[0])
        self.stdout.write(self.style.SUCCESS("Seeded three packages. Active panel package: PKG-1."))
