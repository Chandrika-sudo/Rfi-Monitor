from datetime import date, datetime, time, timedelta
from django.utils import timezone


def next_month(month):
    return date(month.year + (month.month == 12), 1 if month.month == 12 else month.month + 1, 1)

def month_start(day):
    return day.replace(day=1)


def day_time(day):
    return timezone.make_aware(datetime.combine(day, time.min))


def cutoff(day):
    return day_time(day + timedelta(days=1))
