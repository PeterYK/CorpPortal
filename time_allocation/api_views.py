# ruff: noqa: RUF012
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from portal.models import Project

from .models import TimeAllocation


class TimeAllocationAPI(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        date_str = request.query_params.get("date")
        if not date_str:
            return Response({"error": "date required"}, status=status.HTTP_400_BAD_REQUEST)

        employee = request.user.profile.employee
        allocations = TimeAllocation.objects.filter(employee=employee, date=date_str)
        data = [
            {"project_id": a.project_id, "project_name": a.project.name, "hours": a.hours}
            for a in allocations
        ]
        return Response(data)

    def post(self, request):
        date_str = request.data.get("date")
        items = request.data.get("items", [])

        total = sum(item.get("hours", 0) for item in items)
        if total > 100:
            return Response({"error": "Сумма не может превышать 100%"}, status=status.HTTP_400_BAD_REQUEST)

        employee = request.user.profile.employee
        for item in items:
            TimeAllocation.objects.update_or_create(
                employee=employee,
                project_id=item["project_id"],
                date=date_str,
                defaults={"hours": item["hours"]}
            )
        return Response({"status": "ok"})


class FavoriteProjectsAPI(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        projects = request.user.profile.favorite_projects.all()
        data = [{"id": p.id, "name": p.name} for p in projects]
        return Response(data)

    def post(self, request):
        project_id = request.data.get("project_id")
        project = Project.objects.get(id=project_id)
        request.user.profile.favorite_projects.add(project)
        return Response({"status": "added"})

    def delete(self, request, project_id):
        project = Project.objects.get(id=project_id)
        request.user.profile.favorite_projects.remove(project)
        return Response({"status": "removed"})