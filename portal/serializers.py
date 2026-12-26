# ruff: noqa: RUF012

from rest_framework import serializers

from .models import Employee, InfoArticle, Project, Tag, Team, WallPost


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ["id", "name"]

class WallPostSerializer(serializers.ModelSerializer):
    tag = serializers.CharField(source="tag.name", read_only=True)

    class Meta:
        model = WallPost
        fields = ["id", "title", "content", "company", "created_at", "tag"]

class TeamShortSerializer(serializers.ModelSerializer):
    class Meta:
        model = Team
        fields = ["id", "name"]
  
             
class TeamSerializer(serializers.ModelSerializer):
    members = serializers.SerializerMethodField()
    mascot_image_url = serializers.SerializerMethodField()

    class Meta:
        model = Team
        fields = ["id", "name", "description", "mascot_icon", "leaders", "members", "mascot_image_url"]

    def get_members(self, obj):
        return list(obj.members.values_list("id", flat=True))

    def get_mascot_image_url(self, obj):
        if obj.mascot_image:
            request = self.context.get("request")
            if request:
                return request.build_absolute_uri(obj.mascot_image.url)
            return obj.mascot_image.url
        return None

class EmployeeSerializer(serializers.ModelSerializer):
    team = TeamSerializer(read_only=True, allow_null=True)
    manager_id = serializers.IntegerField(source="manager.id", read_only=True, allow_null=True)
    manager_name = serializers.CharField(source="manager.name", read_only=True, allow_null=True)
    team_id = serializers.IntegerField(source="team.id", read_only=True, allow_null=True)
    class Meta:
        model = Employee
        fields = [
            "id", "name", "position", "city", "birthday",
            "email", "telegram", "team", "team_id", "manager_id", "manager_name"
        ]

class InfoArticleSerializer(serializers.ModelSerializer):
    contacts = EmployeeSerializer(many=True, read_only=True)

    class Meta:
        model = InfoArticle
        fields = ["id", "title", "content", "contacts"]

class TeamDetailSerializer(serializers.ModelSerializer):
    leaders = EmployeeSerializer(many=True, read_only=True)
    members = EmployeeSerializer(many=True, read_only=True)

    class Meta:
        model = Team
        fields = ["id", "name", "description", "mascot_icon", "leaders", "members"]

class ProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = ["id", "name"]