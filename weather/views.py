import logging

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from . import services

logger = logging.getLogger(__name__)


class AirTemperatureView(APIView):
    """
    Returns the latest air temperature readings for all Singapore weather stations.
    Backed by data.gov.sg — cached for 5 minutes to avoid unnecessary API calls.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        data = services.get_air_temperature()

        if 'error' in data:
            return Response(
                {'error': True, 'message': data['error']},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        return Response(data)
