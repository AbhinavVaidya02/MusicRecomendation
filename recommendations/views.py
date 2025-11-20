from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.core.cache import cache
from django_ratelimit.decorators import ratelimit
from django.utils.decorators import method_decorator
from .models import Recommendation
from .serializers import RecommendationSerializer
from .tasks import fetch_user_recommendations
from users.models import User


@method_decorator(ratelimit(key='ip', rate='60/m', method='GET'), name='list')
@method_decorator(ratelimit(key='ip', rate='60/m', method='POST'), name='refresh')
class RecommendationViewSet(viewsets.ReadOnlyModelViewSet):
    
    serializer_class = RecommendationSerializer
    
    def get_queryset(self):
        user_id = self.kwargs.get('user_id')
        if user_id:
            return Recommendation.objects.filter(user_id=user_id)
        return Recommendation.objects.none()
    
    def list(self, request, user_id=None):
        
        # Check cache first
        cache_key = f'recommendations:user:{user_id}'
        cached_data = cache.get(cache_key)
        
        if cached_data:
            return Response({
                'user_id': user_id,
                'count': len(cached_data),
                'recommendations': cached_data,
                'source': 'cache'
            })
        
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        
        # Cache the results
        if serializer.data:
            cache.set(cache_key, serializer.data, timeout=3600 * 6)
        
        return Response({
            'user_id': user_id,
            'count': len(serializer.data),
            'recommendations': serializer.data,
            'source': 'database'
        })
    
    @action(detail=False, methods=['post'], url_path='refresh')
    def refresh(self, request, user_id=None):
        
        try:
            # Verify user exists
            user = User.objects.get(id=user_id)
            
            # Trigger async task
            task = fetch_user_recommendations.delay(user_id)
            
            return Response({
                'message': 'Recommendation refresh triggered',
                'user_id': user_id,
                'task_id': task.id,
                'status': 'processing'
            }, status=status.HTTP_202_ACCEPTED)
        
        except User.DoesNotExist:
            return Response({
                'error': 'User not found'
            }, status=status.HTTP_404_NOT_FOUND)
