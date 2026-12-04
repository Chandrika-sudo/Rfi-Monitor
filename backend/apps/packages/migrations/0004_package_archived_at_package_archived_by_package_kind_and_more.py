import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('packages', '0003_demostate'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name='package',
            name='archived_at',
            field=models.DateTimeField(db_index=True, editable=False, null=True),
        ),
        migrations.AddField(
            model_name='package',
            name='archived_by',
            field=models.ForeignKey(editable=False, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='archived_demo_packages', to=settings.AUTH_USER_MODEL),
        ),
        migrations.AddField(
            model_name='package',
            name='kind',
            field=models.CharField(choices=[('REGULAR', 'Regular'), ('PANEL', 'Panel demonstration'), ('TEST', 'Automated test fixture')], default='REGULAR', editable=False, max_length=10),
        ),
        migrations.AddConstraint(
            model_name='package',
            constraint=models.CheckConstraint(condition=models.Q(('kind__in', ['REGULAR', 'PANEL', 'TEST'])), name='valid_package_kind'),
        ),
        migrations.AddConstraint(
            model_name='package',
            constraint=models.CheckConstraint(condition=models.Q(models.Q(('archived_at__isnull', True), ('archived_by__isnull', True)), models.Q(('archived_at__isnull', False), ('archived_by__isnull', False), ('kind__in', ['PANEL', 'TEST'])), _connector='OR'), name='valid_package_archive'),
        ),
        migrations.AddConstraint(
            model_name='package',
            constraint=models.UniqueConstraint(condition=models.Q(('archived_at__isnull', True), ('kind', 'PANEL')), fields=('kind',), name='one_active_panel_package'),
        ),
    ]
