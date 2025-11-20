from django.db import models
from users.models import User


class UserActivity(models.Model):
    
    ACTIVITY_TYPES = [
        ('play', 'Play'),
        ('like', 'Like'),
        ('skip', 'Skip'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='activities')
    track_id = models.CharField(max_length=255)
    track_name = models.CharField(max_length=500)
    artist_name = models.CharField(max_length=500)
    activity_type = models.CharField(max_length=10, choices=ACTIVITY_TYPES)
    metadata = models.JSONField(default=dict, help_text="Additional activity metadata")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'user_activities'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['track_id']),
            models.Index(fields=['activity_type']),
        ]
        verbose_name_plural = 'User Activities'
    
    def __str__(self):
        return f"{self.user.email} - {self.activity_type} - {self.track_name}"
