from rest_framework import viewsets, status
from rest_framework.response import Response
from django_ratelimit.decorators import ratelimit
from django.utils.decorators import method_decorator
from .models import UserActivity
from .serializers import UserActivitySerializer


@method_decorator(ratelimit(key='ip', rate='120/m', method='POST'), name='create')
class UserActivityViewSet(viewsets.ModelViewSet):
    
    queryset = UserActivity.objects.all()
    serializer_class = UserActivitySerializer
    
    def create(self, request, *args, **kwargs):
        
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        
        return Response({
            'message': 'Activity recorded successfully',
            'data': serializer.data
        }, status=status.HTTP_201_CREATED, headers=headers)
