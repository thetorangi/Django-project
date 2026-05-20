import logging
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from . import services

logger = logging.getLogger(__name__)


@login_required
def weather_view(request):
    data = services.get_air_temperature()
    stations = data.get('stations', [])

    # Sort hottest first — more interesting default than alphabetical
    stations_sorted = sorted(
        [s for s in stations if s.get('temperature') is not None],
        key=lambda s: s['temperature'],
        reverse=True,
    )

    return render(request, 'weather/weather.html', {
        'stations': stations_sorted,
        'timestamp': data.get('timestamp', ''),
        'station_count': data.get('station_count', 0),
        'error': data.get('error'),
    })
