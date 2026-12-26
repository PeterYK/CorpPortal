from datetime import date, timedelta

from rest_framework import generics
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from time_allocation.models import TimeAllocation
from .models import Employee, InfoArticle, Project, Tag, Team, WallPost
from .serializers import (
    EmployeeSerializer,
    InfoArticleSerializer,
    ProjectSerializer,
    TagSerializer,
    TeamDetailSerializer,
    TeamSerializer,
    WallPostSerializer,
)


class WallPostListAPI(generics.ListAPIView):
    serializer_class = WallPostSerializer
    pagination_class = None

    def get_queryset(self):
        qs = WallPost.objects.select_related("tag").order_by("-created_at")
        tag_name = self.request.query_params.get("tag")
        if tag_name:
            qs = qs.filter(tag__name=tag_name)
        return qs

class TagListAPI(generics.ListAPIView):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer

class EmployeePagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100

class EmployeeListAPI(generics.ListAPIView):
    serializer_class = EmployeeSerializer
    pagination_class = None

    def get_queryset(self):
        return Employee.objects.select_related("team", "manager").order_by("name")

class TeamListAPI(generics.ListAPIView):
    queryset = Team.objects.all().order_by("name")
    serializer_class = TeamSerializer
    pagination_class = None

class InfoArticleDetailAPI(generics.RetrieveAPIView):
    queryset = InfoArticle.objects.all()
    serializer_class = InfoArticleSerializer

class InfoArticleListAPI(generics.ListAPIView):
    queryset = InfoArticle.objects.all().order_by("title")
    serializer_class = InfoArticleSerializer
    pagination_class = None

class WallPostDetailAPI(generics.RetrieveAPIView):
    queryset = WallPost.objects.select_related("tag")
    serializer_class = WallPostSerializer

class EmployeeDetailAPI(generics.RetrieveAPIView):
    queryset = Employee.objects.select_related("team", "manager")
    serializer_class = EmployeeSerializer

class TeamDetailAPI(generics.RetrieveAPIView):
    queryset = Team.objects.prefetch_related("leaders", "members")
    serializer_class = TeamDetailSerializer

class CustomAuthToken(ObtainAuthToken):
    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        token, _created = Token.objects.get_or_create(user=user)

        # Данные профиля
        profile = getattr(user, 'profile', None)
        employee_data = None
        if profile and profile.employee:
            employee_data = EmployeeSerializer(profile.employee).data

        return Response({
            'token': token.key,
            'user_id': user.pk,
            'username': user.username,
            'employee': employee_data,
        })


class LogoutAPI(APIView):
    def post(self, request):
        request.user.auth_token.delete()
        return Response({"detail": "Logged out"})

class UserProfileAPI(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        print("Authorization header:", request.headers.get("Authorization"))
        user = request.user
        profile = getattr(user, "profile", None)
        employee = profile.employee if profile else None

        if not employee:
            return Response({"error": "Employee not linked"}, status=400)

        today = date.today()
        start_date = date(today.year, 1, 1)
        missed_dates = []

        current = start_date
        while current <= today:
            if current.weekday() < 5:  # только рабочие дни
                total = sum(
                    TimeAllocation.objects.filter(employee=employee, date=current)
                    .values_list("hours", flat=True)
                )
                if total < 100:
                    missed_dates.append(current.isoformat())
            current += timedelta(days=1)

        data = {
            "user_id": user.id,
            "username": user.username,
            "employee": {
                "id": employee.id,
                "name": employee.name,
                "position": employee.position,
                "city": employee.city,
                "birthday": employee.birthday.isoformat() if employee.birthday else None,
                "email": employee.email,
                "telegram": employee.telegram,
                "team": {
                    "id": employee.team.id,
                    "name": employee.team.name,
                    "description": employee.team.description,
                    "mascot_icon": employee.team.mascot_icon,
                } if employee.team else None,
                "team_id": employee.team.id if employee.team else None,
                "manager_id": employee.manager.id if employee.manager else None,
                "manager_name": employee.manager.name if employee.manager else None,
            },
            "favorite_project_ids": list(profile.favorite_projects.values_list("id", flat=True)) if profile else [],
            "missed_dates": missed_dates,  # можно заполнить позже
        }
        return Response(data)

class ProjectListAPI(generics.ListAPIView):
    queryset = Project.objects.all().order_by("name")
    serializer_class = ProjectSerializer
    pagination_class = None