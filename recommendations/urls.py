from django.urls import path
from .views import RecommendationViewSet

urlpatterns = [
    path('<int:user_id>/', RecommendationViewSet.as_view({'get': 'list'}), name='recommendations-list'),
    path('<int:user_id>/refresh/', RecommendationViewSet.as_view({'post': 'refresh'}), name='recommendations-refresh'),
]
