import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('packages', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='MonthlyPlan',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('month', models.DateField()),
                ('planned_metres', models.PositiveIntegerField()),
                ('layer', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to='packages.layer')),
                ('package', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to='packages.package')),
            ],
            options={
                'ordering': ['month', 'id'],
                'constraints': [models.UniqueConstraint(fields=('package', 'layer', 'month'), name='unique_monthly_plan'), models.CheckConstraint(condition=models.Q(('planned_metres__lte', 20000)), name='plan_within_package'), models.CheckConstraint(condition=models.Q(('month__day', 1)), name='plan_month_first_day')],
            },
        ),
    ]
