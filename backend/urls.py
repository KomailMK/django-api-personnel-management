"""URL routing configuration for the personnel and statistics API endpoints."""

from typing import List

from django.urls import URLPattern, path

from . import views

PERSONNEL_PATTERNS: List[URLPattern] = [
    path('personnel/', views.PersonnelView.as_view(), name='personnel-list'),
]

STATISTICS_PATTERNS: List[URLPattern] = [
    path('statistics/', views.StatisticsView.as_view(), name='statistics'),
]

urlpatterns: List[URLPattern] = [
    *PERSONNEL_PATTERNS,
    *STATISTICS_PATTERNS,
]

__all__ = ['urlpatterns']