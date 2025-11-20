
from celery import shared_task
from django.utils import timezone
from datetime import timedelta
from .models import Recommendation
from .spotify_client import SpotifyClient
from users.models import User
from django.core.cache import cache


@shared_task
def fetch_user_recommendations(user_id: int):
    
    try:
        user = User.objects.get(id=user_id)
        profile = user.profile
        
        # Initialize Spotify client
        spotify = SpotifyClient()
        
        # Prepare seeds from user preferences
        seed_genres = profile.favorite_genres[:5] if profile.favorite_genres else None
        seed_artists = []
        
        # Search for artist IDs
        if profile.favorite_artists:
            for artist_name in profile.favorite_artists[:2]:
                artist_id = spotify.search_artist(artist_name)
                if artist_id:
                    seed_artists.append(artist_id)
        
        # Add mood-based parameters
        kwargs = {}
        if profile.moods:
            if 'happy' in profile.moods or 'energetic' in profile.moods:
                kwargs['target_valence'] = 0.8
                kwargs['target_energy'] = 0.7
            elif 'sad' in profile.moods or 'calm' in profile.moods:
                kwargs['target_valence'] = 0.3
                kwargs['target_energy'] = 0.3
        
        # Fetch recommendations
        tracks = spotify.get_recommendations(
            seed_genres=seed_genres,
            seed_artists=seed_artists if seed_artists else None,
            limit=20,
            **kwargs
        )
        
        # Delete old recommendations
        Recommendation.objects.filter(user=user).delete()
        
        # Save new recommendations
        recommendations = []
        for track in tracks:
            recommendations.append(Recommendation(
                user=user,
                track_id=track['track_id'],
                track_name=track['track_name'],
                artist_name=track['artist_name'],
                album_name=track['album_name'],
                preview_url=track['preview_url'],
                spotify_url=track['spotify_url'],
                metadata=track['metadata']
            ))
        
        Recommendation.objects.bulk_create(recommendations)
        
        # Cache the recommendations
        cache_key = f'recommendations:user:{user_id}'
        cache.set(cache_key, tracks, timeout=3600 * 6)  # Cache for 6 hours
        
        return len(recommendations)
    
    except User.DoesNotExist:
        return 0
    except Exception as e:
        print(f"Error fetching recommendations for user {user_id}: {e}")
        return 0


@shared_task
def refresh_all_user_recommendations():
    
    users = User.objects.all()
    count = 0
    
    for user in users:
        try:
            fetch_user_recommendations.delay(user.id)
            count += 1
        except Exception as e:
            print(f"Error queuing refresh for user {user.id}: {e}")
    
    return count
