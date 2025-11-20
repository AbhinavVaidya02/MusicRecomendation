from django.contrib import admin
from .models import Recommendation, SpotifyCache


@admin.register(Recommendation)
class RecommendationAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'track_name', 'artist_name', 'created_at']
    search_fields = ['track_name', 'artist_name', 'user__email']
    list_filter = ['created_at']


@admin.register(SpotifyCache)
class SpotifyCacheAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'cache_key', 'created_at', 'expires_at']
    search_fields = ['cache_key', 'user__email']
    list_filter = ['created_at', 'expires_at']
