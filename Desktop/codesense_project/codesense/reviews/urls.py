from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('start-review/', views.start_review, name='start_review'),
    path('review/<int:session_id>/', views.review_detail, name='review_detail'),
    path('api/track-time/', views.track_time, name='track_time'),
    path('history/', views.review_history, name='review_history'),
    path('test-sessions/', views.test_sessions, name='test_sessions'),
]