from rest_framework import generics
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Employee, InfoArticle, Tag, Team, WallPost
from .serializers import (
    EmployeeSerializer,
    InfoArticleSerializer,
    TagSerializer,
    TeamDetailSerializer,
    TeamSerializer,
    WallPostSerializer,
)


class WallPostListAPI(generics.ListAPIView):
    serializer_class = WallPostSerializer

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
    pagination_class = EmployeePagination

    def get_queryset(self):
        return Employee.objects.select_related("team", "manager").order_by("name")

class TeamListAPI(generics.ListAPIView):
    queryset = Team.objects.all().order_by("name")
    serializer_class = TeamSerializer

class InfoArticleDetailAPI(generics.RetrieveAPIView):
    queryset = InfoArticle.objects.all()
    serializer_class = InfoArticleSerializer

class InfoArticleListAPI(generics.ListAPIView):
    queryset = InfoArticle.objects.all().order_by("title")
    serializer_class = InfoArticleSerializer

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
