from django.urls import path

from .api_views import FavoriteProjectsAPI, TimeAllocationAPI
from .views import AddFavoriteProjectView, TimeAllocationCalendarView, save_allocations

urlpatterns = [
    path("", TimeAllocationCalendarView.as_view(), name="time_allocation"),
    path("add-favorite/", AddFavoriteProjectView.as_view(), name="add_favorite_project"),
    path("save/", save_allocations, name="save_allocations"),
    path("api/", TimeAllocationAPI.as_view(), name="time_allocation_api"),
    path("api/favorites/", FavoriteProjectsAPI.as_view(), name="favorites_api"),
    path("api/favorites/<int:project_id>/", FavoriteProjectsAPI.as_view(), name="favorite_remove"),    
]
