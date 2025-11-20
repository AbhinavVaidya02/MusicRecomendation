from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import Count, Q
from django.utils import timezone
from datetime import timedelta
from activity.models import UserActivity
from recommendations.models import Recommendation
from users.models import User


class AnalyticsSummaryView(APIView):
    
    
    def get(self, request):
        total_users = User.objects.count()
        total_activities = UserActivity.objects.count()
        total_recommendations = Recommendation.objects.count()
        
        # Activity breakdown
        activities_by_type = UserActivity.objects.values('activity_type').annotate(
            count=Count('id')
        )
        
        # Recent activity (last 7 days)
        seven_days_ago = timezone.now() - timedelta(days=7)
        recent_activities = UserActivity.objects.filter(
            created_at__gte=seven_days_ago
        ).count()
        
        # Active users (users with activity in last 7 days)
        active_users = UserActivity.objects.filter(
            created_at__gte=seven_days_ago
        ).values('user').distinct().count()
        
        return Response({
            'summary': {
                'total_users': total_users,
                'active_users_last_7_days': active_users,
                'total_activities': total_activities,
                'recent_activities_last_7_days': recent_activities,
                'total_recommendations': total_recommendations,
            },
            'activities_by_type': list(activities_by_type),
            'timestamp': timezone.now()
        })


class AnalyticsTrendsView(APIView):
    
    def get(self, request):
        # Get most played/liked tracks
        thirty_days_ago = timezone.now() - timedelta(days=30)
        
        # Trending tracks (most interactions)
        trending_tracks = UserActivity.objects.filter(
            created_at__gte=thirty_days_ago,
            activity_type__in=['play', 'like']
        ).values('track_id', 'track_name', 'artist_name').annotate(
            interaction_count=Count('id')
        ).order_by('-interaction_count')[:20]
        
        # Trending artists (most interactions)
        trending_artists = UserActivity.objects.filter(
            created_at__gte=thirty_days_ago,
            activity_type__in=['play', 'like']
        ).values('artist_name').annotate(
            interaction_count=Count('id')
        ).order_by('-interaction_count')[:10]
        
        # Most recommended artists
        top_recommended_artists = Recommendation.objects.filter(
            created_at__gte=thirty_days_ago
        ).values('artist_name').annotate(
            recommendation_count=Count('id')
        ).order_by('-recommendation_count')[:10]
        
        # Analyze genre trends from user profiles
        from users.models import UserProfile
        all_profiles = UserProfile.objects.all()
        
        genre_counts = {}
        for profile in all_profiles:
            for genre in profile.favorite_genres:
                genre_counts[genre] = genre_counts.get(genre, 0) + 1
        
        trending_genres = sorted(
            [{'genre': k, 'user_count': v} for k, v in genre_counts.items()],
            key=lambda x: x['user_count'],
            reverse=True
        )[:10]
        
        return Response({
            'trending_tracks': list(trending_tracks),
            'trending_artists': list(trending_artists),
            'trending_genres': trending_genres,
            'top_recommended_artists': list(top_recommended_artists),
            'period': 'last_30_days',
            'timestamp': timezone.now()
        })


class UserEngagementView(APIView):
     
    def get(self, request, user_id):
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=404)
        
        # Total activities
        total_activities = UserActivity.objects.filter(user=user).count()
        
        # Activities by type
        activities_by_type = UserActivity.objects.filter(user=user).values(
            'activity_type'
        ).annotate(count=Count('id'))
        
        # Recent activity (last 30 days)
        thirty_days_ago = timezone.now() - timedelta(days=30)
        recent_activities = UserActivity.objects.filter(
            user=user,
            created_at__gte=thirty_days_ago
        ).count()
        
        # Most played tracks
        most_played_tracks = UserActivity.objects.filter(
            user=user,
            activity_type='play'
        ).values('track_id', 'track_name', 'artist_name').annotate(
            play_count=Count('id')
        ).order_by('-play_count')[:10]
        
        # Liked tracks
        liked_tracks = UserActivity.objects.filter(
            user=user,
            activity_type='like'
        ).values('track_id', 'track_name', 'artist_name').annotate(
            like_count=Count('id')
        ).order_by('-like_count')[:10]
        
        # Recommendations count
        recommendations_count = Recommendation.objects.filter(user=user).count()
        
        # User preferences
        profile = user.profile
        
        return Response({
            'user_id': user_id,
            'username': user.username,
            'email': user.email,
            'engagement': {
                'total_activities': total_activities,
                'recent_activities_last_30_days': recent_activities,
                'activities_by_type': list(activities_by_type),
                'recommendations_received': recommendations_count,
            },
            'most_played_tracks': list(most_played_tracks),
            'liked_tracks': list(liked_tracks),
            'preferences': {
                'favorite_genres': profile.favorite_genres,
                'favorite_artists': profile.favorite_artists,
                'moods': profile.moods,
            },
            'timestamp': timezone.now()
        })
