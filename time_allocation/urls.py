from django.urls import path

from .views import TimeAllocationCalendarView

urlpatterns = [
    path("", TimeAllocationCalendarView.as_view(), name="time_allocation"),
]
