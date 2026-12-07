from datetime import timedelta

from django.db.models import Count, Q
from django.utils import timezone
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Person
from .serializers import PersonSerializer


class PersonnelView(APIView):
    """
    API View to handle personnel data operations.
    """

    def get(self, request):
        personnel = Person.objects.all()
        serializer = PersonSerializer(personnel, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = PersonSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class StatisticsView(APIView):
    """
    API View to get dashboard statistics.
    """

    def get(self, request):
        now = timezone.now()
        current_month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        yesterday_start = (now - timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
        yesterday_end = yesterday_start + timedelta(days=1)
        last_month_start = (current_month_start - timedelta(days=1)).replace(day=1)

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

        personnel_this_month = counts['personnel_this_month']
        personnel_last_month = counts['personnel_last_month']

        if personnel_last_month > 0:
            month_change = ((personnel_this_month - personnel_last_month) / personnel_last_month) * 100
        else:
            month_change = 100 if personnel_this_month > 0 else 0

        # Department breakdown ordered by largest department first
        department_counts = (
            Person.objects.values('department')
            .annotate(count=Count('id'))
            .order_by('-count', 'department')
        )

        stats = {
            'total_personnel': counts['total_personnel'],
            'personnel_this_month': personnel_this_month,
            'personnel_yesterday': counts['personnel_yesterday'],
            'month_change_percentage': round(month_change, 1),
            'database_status': 'Connected',
            'department_breakdown': list(department_counts),
        }

        return Response(stats)