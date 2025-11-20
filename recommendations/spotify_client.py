
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
from django.conf import settings
from typing import List, Dict, Any


class SpotifyClient:
    
    def __init__(self):
        self.client_credentials_manager = SpotifyClientCredentials(
            client_id=settings.SPOTIFY_CLIENT_ID,
            client_secret=settings.SPOTIFY_CLIENT_SECRET
        )
        self.sp = spotipy.Spotify(client_credentials_manager=self.client_credentials_manager)
    
    def get_recommendations(
        self, 
        seed_genres: List[str] = None,
        seed_artists: List[str] = None,
        seed_tracks: List[str] = None,
        limit: int = 20,
        **kwargs
    ) -> List[Dict[str, Any]]:
        
        try:
            if not any([seed_genres, seed_artists, seed_tracks]):
                seed_genres = ['pop']  # Default genre
            
            results = self.sp.recommendations(
                seed_genres=seed_genres,
                seed_artists=seed_artists,
                seed_tracks=seed_tracks,
                limit=limit,
                **kwargs
            )
            
            tracks = []
            for track in results.get('tracks', []):
                tracks.append({
                    'track_id': track['id'],
                    'track_name': track['name'],
                    'artist_name': ', '.join([artist['name'] for artist in track['artists']]),
                    'album_name': track['album']['name'],
                    'preview_url': track.get('preview_url'),
                    'spotify_url': track['external_urls']['spotify'],
                    'metadata': {
                        'duration_ms': track['duration_ms'],
                        'popularity': track['popularity'],
                        'explicit': track['explicit'],
                        'album_image': track['album']['images'][0]['url'] if track['album']['images'] else None,
                    }
                })
            
            return tracks
        except Exception as e:
            print(f"Error fetching Spotify recommendations: {e}")
            return []
    
    def search_artist(self, artist_name: str) -> str:
        try:
            results = self.sp.search(q=f'artist:{artist_name}', type='artist', limit=1)
            artists = results.get('artists', {}).get('items', [])
            if artists:
                return artists[0]['id']
            return None
        except Exception as e:
            print(f"Error searching for artist {artist_name}: {e}")
            return None
    
    def get_genre_seeds(self) -> List[str]:
        try:
            return self.sp.recommendation_genre_seeds()['genres']
        except Exception as e:
            print(f"Error fetching genre seeds: {e}")
            return []
