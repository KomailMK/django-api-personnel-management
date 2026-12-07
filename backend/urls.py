"""URL routing configuration for the personnel and statistics API endpoints."""

from django.urls import path

from . import views

PERSONNEL_PATTERNS = [
    path('personnel/', views.PersonnelView.as_view(), name='personnel-list'),
]

STATISTICS_PATTERNS = [
    path('statistics/', views.StatisticsView.as_view(), name='statistics'),
]

urlpatterns = [
    *PERSONNEL_PATTERNS,
    *STATISTICS_PATTERNS,
]