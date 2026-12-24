# from django.shortcuts import render
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView
from django.db.models import Q
from django.views.generic import DetailView, ListView, TemplateView

from .models import Employee, InfoArticle, Tag, Team, WallPost


class WallListView(LoginRequiredMixin, ListView):
    model = WallPost
    template_name = "wall.html"
    context_object_name = "posts"
    paginate_by = 10
    login_url = "/login/"

    def get_queryset(self):
        qs = super().get_queryset().select_related("tag")
        tag_name = self.request.GET.get("tag")
        if tag_name:
            qs = qs.filter(tag__name=tag_name)
        return qs.order_by("-created_at")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["tags"] = Tag.objects.all()
        context["current_tag"] = self.request.GET.get("tag")
        return context

class ColleaguesListView(LoginRequiredMixin, ListView):
    model = Employee
    template_name = "colleagues.html"
    context_object_name = "employees"
    paginate_by = 20
    login_url = "/login/"

    def get_queryset(self):
        qs = Employee.objects.select_related("team", "manager").order_by("name")
        q = self.request.GET.get("q", "").strip()
        if q:
            qs = qs.filter(
                Q(name__icontains=q) |
                Q(position__icontains=q) |
                Q(city__icontains=q) |
                Q(team__name__icontains=q) |
                Q(email__icontains=q) |
                Q(telegram__icontains=q)
            )
        return qs

class TeamsListView(LoginRequiredMixin, ListView):
    model = Team
    template_name = "teams.html"
    context_object_name = "teams"
    login_url = "/login/"

    def get_queryset(self):
        return Team.objects.all().order_by("name")

class UsefulInfoListView(LoginRequiredMixin, ListView):
    model = InfoArticle
    template_name = "useful_info.html"
    context_object_name = "articles"
    login_url = "/login/"

    def get_queryset(self):
        return InfoArticle.objects.all().order_by("title")

class WallPostDetailView(LoginRequiredMixin, DetailView):
    model = WallPost
    template_name = "wall_post_detail.html"
    context_object_name = "post"
    login_url = "/login/"

class EmployeeDetailView(LoginRequiredMixin, DetailView):
    model = Employee
    template_name = "employee_detail.html"
    context_object_name = "employee"
    login_url = "/login/"

class TeamDetailView(LoginRequiredMixin, DetailView):
    model = Team
    template_name = "team_detail.html"
    context_object_name = "team"
    login_url = "/login/"

class UsefulInfoDetailView(LoginRequiredMixin, DetailView):
    model = InfoArticle
    template_name = "useful_info_detail.html"
    context_object_name = "article"
    login_url = "/login/"

class CustomLoginView(LoginView):
    template_name = "login.html"
    redirect_authenticated_user = True
    next_page = "/"
    
class ProfileView(LoginRequiredMixin, TemplateView):
    template_name = "profile.html"
    login_url = "/login/"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        profile = getattr(user, 'profile', None)
        context['employee'] = profile.employee if profile else None
        return context
