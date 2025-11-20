from django.db import models
from users.models import User


class Recommendation(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='recommendations')
    track_id = models.CharField(max_length=255)
    track_name = models.CharField(max_length=500)
    artist_name = models.CharField(max_length=500)
    album_name = models.CharField(max_length=500, blank=True)
    preview_url = models.URLField(blank=True, null=True)
    spotify_url = models.URLField()
    metadata = models.JSONField(default=dict, help_text="Additional track metadata")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'recommendations'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['track_id']),
        ]
    
    def __str__(self):
        return f"{self.track_name} by {self.artist_name} for {self.user.email}"


class SpotifyCache(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='spotify_cache')
    cache_key = models.CharField(max_length=255, db_index=True)
    cache_data = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    
    class Meta:
        db_table = 'spotify_cache'
        unique_together = ['user', 'cache_key']
        indexes = [
            models.Index(fields=['cache_key', 'expires_at']),
        ]
    
    def __str__(self):
        return f"Cache {self.cache_key} for {self.user.email}"
