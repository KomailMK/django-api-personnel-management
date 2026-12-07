import logging
from datetime import timedelta

from django.db.models import Count, Q
from django.utils import timezone
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Person
from .serializers import PersonSerializer

logger = logging.getLogger(__name__)


def _build_stat_windows(now):
    """Compute month-to-date, previous-month, and yesterday UTC/local boundaries."""
    current_month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    yesterday_start = (now - timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    yesterday_end = yesterday_start + timedelta(days=1)
    last_month_start = (current_month_start - timedelta(days=1)).replace(day=1)
    return current_month_start, last_month_start, yesterday_start, yesterday_end


def _compute_month_change(current_count: int, previous_count: int) -> float:
    if previous_count > 0:
        change = ((current_count - previous_count) / previous_count) * 100.0
    else:
        change = 100.0 if current_count > 0 else 0.0
    return round(change, 1)


class PersonnelView(APIView):
    """
    API View to handle personnel data operations.
    """

    def get(self, request):
        queryset = Person.objects.only(
            'id', 'name', 'department', 'face_encoding', 'created_at'
        ).order_by('-created_at')

        department = request.query_params.get('department')
        if department:
            queryset = queryset.filter(department__iexact=department.strip())

        serializer = PersonSerializer(queryset, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = PersonSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        person = serializer.save()
        logger.info("Registered personnel id=%s department=%s", person.id, person.department)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class StatisticsView(APIView):
    """
    API View to get dashboard statistics.
    """

    def get(self, request):
        current_month_start, last_month_start, yesterday_start, yesterday_end = (
            _build_stat_windows(timezone.now())
        )

        counts = Person.objects.aggregate(
            total_personnel=Count('id'),
            personnel_this_month=Count('id', filter=Q(created_at__gte=current_month_start)),
            personnel_yesterday=Count(
                'id',
                filter=Q(created_at__gte=yesterday_start, created_at__lt=yesterday_end),
            ),
            personnel_last_month=Count(
                'id',
                filter=Q(created_at__gte=last_month_start, created_at__lt=current_month_start),
            ),
        )

        month_change = _compute_month_change(
            counts['personnel_this_month'],
            counts['personnel_last_month'],
        )

        # Department breakdown ordered by largest department first
        department_counts = (
            Person.objects.values('department')
            .annotate(count=Count('id'))
            .order_by('-count', 'department')
        )

        stats = {
            'total_personnel': counts['total_personnel'],
            'personnel_this_month': counts['personnel_this_month'],
            'personnel_yesterday': counts['personnel_yesterday'],
            'month_change_percentage': month_change,
            'database_status': 'Connected',
            'department_breakdown': list(department_counts),
        }

        return Response(stats)