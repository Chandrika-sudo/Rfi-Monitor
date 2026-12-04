import os
from apps.accounts.models import Company, User
from apps.audit.services import record
from apps.packages.models import Layer, Membership, Package


def ensure(model, actor=None, **values):
    entity, created = model.objects.get_or_create(**values)
    if created:
        record(actor, "seed_create", entity, package=entity if model == Package else getattr(entity, "package", None))
    return entity


def setup_accounts():
    companies = [ensure(Company, name=name) for name in ["Rodic Roads", "Highway Builders"]]
    accounts = {}
    specs = [("admin", "ADMIN", None), ("manager", "MANAGER", None),
             ("engineer1", "ENGINEER", None), ("engineer2", "ENGINEER", None),
             ("contractor", "CONTRACTOR", companies[0]), ("contractor2", "CONTRACTOR", companies[1])]
    for username, role, company in specs:
        account, created = User.objects.get_or_create(username=username, defaults={
            "role": role, "company": company, "is_staff": role == "ADMIN", "is_superuser": role == "ADMIN"})
        if created:
            account.set_password(os.environ["DEMO_PASSWORD"])
            account.save()
            record(account, "seed_create_user", account)
        accounts[username] = account
    return accounts


def setup_layers():
    names = [("EMB", "Embankment"), ("SG", "Subgrade"), ("GSB", "Granular Sub Base"),
             ("WMM", "Wet Mix Macadam"), ("DBM", "Dense Bituminous Macadam"), ("BC", "Bituminous Concrete")]
    return [ensure(Layer, code=code, name=name, position=index)
            for index, (code, name) in enumerate(names, 1)]


def setup_package(code, accounts, kind="REGULAR"):
    package = ensure(Package, accounts["admin"], code=code, name=f"Road package {code}", kind=kind)
    for user in accounts.values():
        ensure(Membership, accounts["admin"], package=package, user=user)
    return package
