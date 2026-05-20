import logging
import time

import requests
from django.conf import settings
from django.core.cache import cache

logger = logging.getLogger(__name__)

WEATHER_API_URL = 'https://api.data.gov.sg/v1/environment/air-temperature'
CACHE_KEY = 'weather:air_temperature'


def _fetch_air_temperature():
    """Hit the data.gov.sg API and return raw JSON. Logs the response time."""
    start = time.monotonic()
    try:
        resp = requests.get(WEATHER_API_URL, timeout=10)
        elapsed = (time.monotonic() - start) * 1000
        logger.debug('GET %s → %s in %.1f ms', WEATHER_API_URL, resp.status_code, elapsed)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.Timeout:
        logger.error('Timeout fetching weather data')
    except requests.exceptions.HTTPError as e:
        logger.error('HTTP error fetching weather data: %s', e)
    except requests.exceptions.RequestException as e:
        logger.error('Weather API request failed: %s', e)
    return None


def _parse_readings(raw):
    """
    The API returns stations and readings separately — we merge them here
    so each station object has its temperature reading attached to it.

    API shape:
      items[0].readings  → [{station_id, value}]
      metadata.stations  → [{id, name, location: {latitude, longitude}}]
    """
    try:
        items = raw.get('items', [])
        if not items:
            return []

        latest = items[0]
        timestamp = latest.get('timestamp', '')
        readings_map = {r['station_id']: r['value'] for r in latest.get('readings', [])}

        stations = raw.get('metadata', {}).get('stations', [])
        result = []
        for station in stations:
            sid = station['id']
            result.append({
                'station_id': sid,
                'name': station.get('name', sid),
                'latitude': station.get('location', {}).get('latitude'),
                'longitude': station.get('location', {}).get('longitude'),
                'temperature': readings_map.get(sid),
                'unit': '°C',
                'timestamp': timestamp,
            })
        return result

    except (KeyError, IndexError, TypeError) as e:
        logger.error('Failed to parse weather data: %s', e)
        return []


def get_air_temperature():
    """
    Return current air temperature for all Singapore stations.
    We cache this for 5 minutes since readings don't update that frequently.
    """
    cached = cache.get(CACHE_KEY)
    if cached is not None:
        logger.debug('Cache HIT: weather data')
        return cached

    logger.debug('Cache MISS: fetching weather data from data.gov.sg')
    raw = _fetch_air_temperature()

    if raw is None:
        return {'error': 'Weather data unavailable.', 'stations': []}

    stations = _parse_readings(raw)
    timestamp = ''
    if raw.get('items'):
        timestamp = raw['items'][0].get('timestamp', '')

    result = {
        'timestamp': timestamp,
        'station_count': len(stations),
        'stations': stations,
    }

    cache.set(CACHE_KEY, result, timeout=settings.CACHE_TTL_WEATHER)
    return result
