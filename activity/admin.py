from django.contrib import admin
from .models import UserActivity


@admin.register(UserActivity)
class UserActivityAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'track_name', 'artist_name', 'activity_type', 'created_at']
    search_fields = ['track_name', 'artist_name', 'user__email']
    list_filter = ['activity_type', 'created_at']
