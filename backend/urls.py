"""URL routing configuration for the personnel and statistics API endpoints."""

from django.urls import path

from . import views

urlpatterns = [
    path('personnel/', views.PersonnelView.as_view(), name='personnel-list'),
    path('statistics/', views.StatisticsView.as_view(), name='statistics'),
]