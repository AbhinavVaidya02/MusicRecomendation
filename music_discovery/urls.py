
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('users/', include('users.urls')),
    path('recommendations/', include('recommendations.urls')),
    path('activity/', include('activity.urls')),
    path('analytics/', include('analytics.urls')),
]
