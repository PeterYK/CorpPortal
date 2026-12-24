import calendar

from django.contrib.auth.mixins import LoginRequiredMixin
from django.utils import timezone
from django.views.generic import TemplateView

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
        today = timezone.now().date()
        year = int(self.request.GET.get("year", today.year))
        month = int(self.request.GET.get("month", today.month))

        context["year"] = year
        context["month"] = month
        context["calendar"] = calendar.monthcalendar(year, month)
        context["today"] = today
        context["month_name"] = MONTHS_RU.get(month, "")
        return context

