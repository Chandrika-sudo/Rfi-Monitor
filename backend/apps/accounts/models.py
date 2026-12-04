from django.contrib.auth.models import AbstractUser
from django.db import models


class Company(models.Model):
    name = models.CharField(max_length=150, unique=True)

    def __str__(self):
        return self.name


class User(AbstractUser):
    class Role(models.TextChoices):
        CONTRACTOR = "CONTRACTOR", "Contractor"
        ENGINEER = "ENGINEER", "Engineer"
        MANAGER = "MANAGER", "Project Manager"
        ADMIN = "ADMIN", "Admin"

    role = models.CharField(max_length=16, choices=Role.choices)
    company = models.ForeignKey(Company, null=True, blank=True, on_delete=models.PROTECT)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=models.Q(role__in=[
                "CONTRACTOR", "ENGINEER", "MANAGER", "ADMIN"]), name="valid_user_role"),
            models.CheckConstraint(condition=(models.Q(role="CONTRACTOR", company__isnull=False)
                                   | ~models.Q(role="CONTRACTOR")), name="contractor_has_company"),
        ]
