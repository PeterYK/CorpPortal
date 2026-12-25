from calendar import monthrange
from datetime import date

from django.utils import timezone

from .models import TimeAllocation


def unfilled_count(request):
    if not request.user.is_authenticated:
        return {"unfilled_count": 0}

    profile = getattr(request.user, "profile", None)
    employee = profile.employee if profile else None
    if not employee:
        return {"unfilled_count": 0}

    today = timezone.localdate()
    year = today.year
    count = 0

    for month in range(1, today.month + 1):
        days_in_month = monthrange(year, month)[1]
        for day in range(1, days_in_month + 1):
            current = date(year, month, day)
            if current > today or current.weekday() >= 5:
                continue
            total = sum(
                TimeAllocation.objects.filter(employee=employee, date=current)
                .values_list("hours", flat=True)
            )
            if total < 100:
                count += 1

    return {"unfilled_count": count}