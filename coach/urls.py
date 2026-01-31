"""
URL configuration for the coach app
"""
from django.urls import path
from . import views

app_name = 'coach'

urlpatterns = [
    # Main pages
    path('', views.index, name='index'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('community/', views.CommunityView.as_view(), name='community'),
    path('analysis/', views.analysis_view, name='analysis'),
    path('progress/', views.progress_view, name='progress'),
    
    # API endpoints
    path('api/analyze/', views.analyze_text, name='analyze_text'),
    path('api/progress/', views.user_progress, name='user_progress'),
    path('api/community/', views.community_posts, name='community_posts'),
]
