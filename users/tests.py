"""
Tests for users app
"""
import pytest
from django.contrib.auth import get_user_model
from users.models import UserProfile

User = get_user_model()


@pytest.mark.django_db
class TestUserModel:
    """Test User model"""
    
    def test_create_user(self):
        """Test creating a new user"""
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        assert user.username == 'testuser'
        assert user.email == 'test@example.com'
        assert user.check_password('testpass123')
    
    def test_user_profile_creation(self):
        """Test user profile is created with user"""
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        profile = UserProfile.objects.create(
            user=user,
            favorite_genres=['pop', 'rock'],
            favorite_artists=['Artist 1'],
            moods=['happy']
        )
        assert profile.user == user
        assert 'pop' in profile.favorite_genres
