"""
WebSocket routing configuration for the coach app
"""
from django.urls import re_path, path
from . import consumers

websocket_urlpatterns = [
    re_path(r'ws/analysis/$', consumers.AnalysisConsumer.as_asgi()),
    re_path(r'ws/community/$', consumers.CommunityConsumer.as_asgi()),
    re_path(r'ws/progress/$', consumers.ProgressConsumer.as_asgi()),
    re_path(r'ws/analysis/(?P<room_name>\w+)/$', consumers.AnalysisConsumer.as_asgi()),
]
