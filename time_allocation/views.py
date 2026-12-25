import calendar
from calendar import monthrange
from datetime import date

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect
from django.utils import timezone
from django.views import View
from django.views.generic import TemplateView

from portal.models import Project

from .models import TimeAllocation

MONTHS_RU = {
    1: "Январь", 2: "Февраль", 3: "Март", 4: "Апрель",
    5: "Май", 6: "Июнь", 7: "Июль", 8: "Август",
    9: "Сентябрь", 10: "Октябрь", 11: "Ноябрь", 12: "Декабрь",
}

class TimeAllocationCalendarView(LoginRequiredMixin, TemplateView):
    template_name = "calendar.html"
    login_url = "/login/"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        today = timezone.localdate()
        year = int(self.request.GET.get("year", today.year))
        month = int(self.request.GET.get("month", today.month))

        employee = getattr(self.request.user, "profile", None)
        employee = employee.employee if employee else None

        profile = self.request.user.profile

        selected_date_str = self.request.GET.get("date")
        if selected_date_str:
            try:
                selected_date = date.fromisoformat(selected_date_str)
            except ValueError:
                selected_date = today
        else:
            selected_date = today

        allocations = {}
        if employee:
            qs = TimeAllocation.objects.filter(employee=employee, date=selected_date)
            allocations = {a.project_id: a.hours for a in qs}

        projects_with_hours = []
        for project in profile.favorite_projects.all():
            projects_with_hours.append({
                "project": project,
                "hours": allocations.get(project.id, 0),
            })
        context["projects_with_hours"] = projects_with_hours
        context["selected_date"] = selected_date
        context["favorite_projects"] = profile.favorite_projects.all()
        context["year"] = year
        context["month"] = month
        context["calendar"] = calendar.monthcalendar(year, month)
        context["today"] = today
        context["month_name"] = MONTHS_RU.get(month, "")
        context["unfilled_days"] = self.get_unfilled_days(employee, year, month)
        context["all_projects"] = Project.objects.all().order_by("name")
        return context

    def get_unfilled_days(self, employee, year, month):
        days_in_month = monthrange(year, month)[1]
        unfilled = []
        for day in range(1, days_in_month + 1):
            current = date(year, month, day)
            if current.weekday() >= 5:  # выходные
                continue
            allocations = TimeAllocation.objects.filter(employee=employee, date=current)
            total = sum(a.hours for a in allocations)
            if total < 100:
                unfilled.append(day)
        return unfilled

class AddFavoriteProjectView(LoginRequiredMixin, View):
    def post(self, request):
        project_ids = request.POST.getlist("projects")
        profile = request.user.profile
        projects = Project.objects.filter(id__in=project_ids)
        profile.favorite_projects.add(*projects)
        return redirect("time_allocation")

def save_allocations(request):
    if request.method == "POST":
        total = 0
        data = {}
        for key, value in request.POST.items():
            if key.startswith("project_"):
                hours = int(value or 0)
                total += hours
                data[key] = hours

        date_str = request.POST.get("date")

        if total > 100:
            messages.error(request, "Сумма трудозатрат за день не может превышать 100%")
            return redirect(f"/time-allocation/?date={date_str}")

        employee = request.user.profile.employee
        for key, hours in data.items():
            project_id = key.split("_")[1]
            TimeAllocation.objects.update_or_create(
                employee=employee,
                project_id=project_id,
                date=date_str,
                defaults={"hours": hours}
            )
        messages.success(request, "Сохранено")
        return redirect(f"/time-allocation/?date={date_str}")

    return redirect("time_allocation")