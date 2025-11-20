from django.urls import path
from .views import AnalyticsSummaryView, AnalyticsTrendsView, UserEngagementView

urlpatterns = [
    path('summary/', AnalyticsSummaryView.as_view(), name='analytics-summary'),
    path('trends/', AnalyticsTrendsView.as_view(), name='analytics-trends'),
    path('user/<int:user_id>/', UserEngagementView.as_view(), name='user-engagement'),
]
