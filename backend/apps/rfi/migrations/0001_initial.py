from django.contrib.postgres.operations import BtreeGistExtension
import django.contrib.postgres.constraints
import django.contrib.postgres.fields.ranges
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('accounts', '0001_initial'),
        ('packages', '0001_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        BtreeGistExtension(),
        migrations.CreateModel(
            name='Reservation',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('start', models.PositiveIntegerField()),
                ('end', models.PositiveIntegerField()),
                ('span', models.GeneratedField(db_persist=True, expression=models.Func(models.F('start'), models.F('end'), models.Value('[)'), function='int4range'), output_field=django.contrib.postgres.fields.ranges.IntegerRangeField())),
                ('layer', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to='packages.layer')),
                ('package', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to='packages.package')),
            ],
        ),
        migrations.CreateModel(
            name='ApprovedSegment',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('approved_at', models.DateTimeField(db_index=True)),
                ('engineer', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to=settings.AUTH_USER_MODEL)),
                ('reservation', models.OneToOneField(on_delete=django.db.models.deletion.PROTECT, related_name='approval', to='rfi.reservation')),
            ],
        ),
        migrations.CreateModel(
            name='Revision',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('revision', models.PositiveIntegerField(default=0)),
                ('start', models.PositiveIntegerField()),
                ('end', models.PositiveIntegerField()),
                ('status', models.CharField(choices=[('DRAFT', 'Draft'), ('SUBMITTED', 'Submitted'), ('SCHEDULED', 'Scheduled'), ('INSPECTED', 'Inspected'), ('APPROVED', 'Approved'), ('REJECTED', 'Rejected'), ('PARTLY_APPROVED', 'Partly Approved')], default='DRAFT', max_length=20)),
                ('version', models.PositiveIntegerField(default=1)),
                ('notes', models.TextField(blank=True, max_length=5000)),
                ('reason', models.TextField(blank=True, max_length=2000)),
                ('submitted_at', models.DateTimeField(null=True)),
                ('decided_at', models.DateTimeField(null=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('parent', models.ForeignKey(null=True, on_delete=django.db.models.deletion.PROTECT, related_name='children', to='rfi.revision')),
            ],
            options={
                'ordering': ['-id'],
            },
        ),
        migrations.AddField(
            model_name='reservation',
            name='revision',
            field=models.OneToOneField(on_delete=django.db.models.deletion.PROTECT, related_name='reservation', to='rfi.revision'),
        ),
        migrations.CreateModel(
            name='Inspection',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('scheduled_at', models.DateTimeField()),
                ('inspected_at', models.DateTimeField(null=True)),
                ('notes', models.TextField(blank=True, max_length=5000)),
                ('engineer', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to=settings.AUTH_USER_MODEL)),
                ('revision', models.OneToOneField(on_delete=django.db.models.deletion.PROTECT, related_name='inspection', to='rfi.revision')),
            ],
        ),
        migrations.CreateModel(
            name='RFI',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('number', models.CharField(max_length=80, unique=True)),
                ('next_revision', models.PositiveIntegerField(default=1)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('company', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to='accounts.company')),
                ('layer', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to='packages.layer')),
                ('owner', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to=settings.AUTH_USER_MODEL)),
                ('package', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to='packages.package')),
            ],
        ),
        migrations.AddField(
            model_name='revision',
            name='rfi',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='revisions', to='rfi.rfi'),
        ),
        migrations.AddConstraint(
            model_name='reservation',
            constraint=models.CheckConstraint(condition=models.Q(('end__lte', 20000), ('start__lt', models.F('end'))), name='valid_reservation_range'),
        ),
        migrations.AddConstraint(
            model_name='reservation',
            constraint=django.contrib.postgres.constraints.ExclusionConstraint(expressions=[('package', '='), ('layer', '='), ('span', '&&')], name='no_reserved_overlap'),
        ),
        migrations.AddIndex(
            model_name='revision',
            index=models.Index(fields=['status', 'submitted_at'], name='rfi_revisio_status_9c142c_idx'),
        ),
        migrations.AddIndex(
            model_name='revision',
            index=models.Index(fields=['rfi', 'start', 'end'], name='rfi_revisio_rfi_id_55dc5b_idx'),
        ),
        migrations.AddConstraint(
            model_name='revision',
            constraint=models.UniqueConstraint(fields=('rfi', 'revision'), name='unique_rfi_revision'),
        ),
        migrations.AddConstraint(
            model_name='revision',
            constraint=models.CheckConstraint(condition=models.Q(('end__lte', 20000), ('start__lt', models.F('end'))), name='valid_revision_range'),
        ),
        migrations.AddConstraint(
            model_name='revision',
            constraint=models.CheckConstraint(condition=models.Q(('status__in', ['DRAFT', 'SUBMITTED', 'SCHEDULED', 'INSPECTED', 'APPROVED', 'REJECTED', 'PARTLY_APPROVED'])), name='valid_rfi_status'),
        ),
        migrations.AddConstraint(
            model_name='revision',
            constraint=models.CheckConstraint(condition=models.Q(models.Q(('status__in', ['REJECTED', 'PARTLY_APPROVED']), _negated=True), models.Q(('reason', ''), _negated=True), _connector='OR'), name='rejection_reason_required'),
        ),
    ]

