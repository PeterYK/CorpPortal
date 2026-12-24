# ruff: noqa: RUF012
from django.db import models

from portal.models import Employee, Project


class TimeAllocation(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="allocations")
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="allocations")
    date = models.DateField()
    hours = models.PositiveIntegerField(default=0, verbose_name="Процент (0-100)")

    class Meta:
        unique_together = ["employee", "project", "date"]
        ordering = ["-date"]

