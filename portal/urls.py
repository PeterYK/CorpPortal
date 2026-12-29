from django.contrib.auth.views import LogoutView
from django.urls import path

from .api_views import (
    CustomAuthToken,
    EmployeeDetailAPI,
    EmployeeListAPI,
    InfoArticleDetailAPI,
    InfoArticleListAPI,
    LogoutAPI,
    ProjectListAPI,
    TagListAPI,
    TeamDetailAPI,
    TeamListAPI,
    UserProfileAPI,
    WallPostDetailAPI,
    WallPostListAPI,
)
from .views import (
    ColleaguesListView,
    CustomLoginView,
    EmployeeDetailView,
    ProfileView,
    TeamDetailView,
    TeamsListView,
    UsefulInfoDetailView,
    UsefulInfoListView,
    WallListView,
    WallPostDetailView,
)

urlpatterns = [
    # Главная страница (пока это стена)
    path('', WallListView.as_view(), name='home'),

    # Основные страницы
    path("wall/", WallListView.as_view(), name="wall"),
    path("wall/<int:pk>/", WallPostDetailView.as_view(), name="wall_post_detail"),

    path("colleagues/", ColleaguesListView.as_view(), name="colleagues"),
    path("colleagues/<int:pk>/", EmployeeDetailView.as_view(), name="employee_detail"),

    path("teams/", TeamsListView.as_view(), name="teams"),
    path("teams/<int:pk>/", TeamDetailView.as_view(), name="team_detail"),

    path("useful-info/", UsefulInfoListView.as_view(), name="useful_info"),
    path("useful-info/<int:pk>/", UsefulInfoDetailView.as_view(), name="useful_info_detail"),
    path("profile/", ProfileView.as_view(), name="profile"),

    path("login/", CustomLoginView.as_view(), name="login"),
    path("logout/", LogoutView.as_view(next_page="login"), name="logout"),

    # API
    path("api/wall/posts/", WallPostListAPI.as_view(), name="api_wall_posts"),
    path("api/wall/posts/<int:pk>/", WallPostDetailAPI.as_view(), name="api_wall_post_detail"),
    path("api/wall/tags/", TagListAPI.as_view(), name="api_wall_tags"),
    path("api/colleagues/", EmployeeListAPI.as_view(), name="api_colleagues"),
    path("api/colleagues/<int:pk>/", EmployeeDetailAPI.as_view(), name="api_employee_detail"),
    path("api/teams/", TeamListAPI.as_view(), name="api_teams"),
    path("api/teams/<int:pk>/", TeamDetailAPI.as_view(), name="api_team_detail"),
    path("api/useful-info/", InfoArticleListAPI.as_view(), name="api_useful_info"),
    path("api/useful-info/<int:pk>/", InfoArticleDetailAPI.as_view(), name="api_useful_info_detail"),
    path("api/login/", CustomAuthToken.as_view(), name="api_login"),
    path("api/logout/", LogoutAPI.as_view(), name="api_logout"),
    path("api/profile/", UserProfileAPI.as_view(), name="user_profile"),
    path("api/projects/", ProjectListAPI.as_view(), name="project_list"),
]