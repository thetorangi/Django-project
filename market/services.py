import logging
import time

import requests
from django.conf import settings
from django.core.cache import cache

logger = logging.getLogger(__name__)

BINANCE_TICKER_URL = 'https://api.binance.com/api/v3/ticker/24hr'

CACHE_KEY_ALL = 'binance:all_tickers'
CACHE_KEY_SYMBOL = 'binance:ticker:{symbol}'


def _fetch_with_timing(url, params=None):
    """Hit a URL and log how long it took. Returns parsed JSON or None on any failure."""
    start = time.monotonic()
    try:
        resp = requests.get(url, params=params, timeout=10)
        elapsed = (time.monotonic() - start) * 1000
        logger.debug('GET %s → %s in %.1f ms', url, resp.status_code, elapsed)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.Timeout:
        logger.error('Timeout fetching %s', url)
    except requests.exceptions.HTTPError as e:
        logger.error('HTTP error fetching %s: %s', url, e)
    except requests.exceptions.RequestException as e:
        logger.error('Request failed for %s: %s', url, e)
    return None


def _compute_trend(price_change_pct):
    """Turn a raw percentage string into UP / DOWN / NEUTRAL."""
    try:
        pct = float(price_change_pct)
    except (TypeError, ValueError):
        return 'NEUTRAL'

    if pct > 0.5:
        return 'UP'
    elif pct < -0.5:
        return 'DOWN'
    return 'NEUTRAL'


def _enrich_ticker(ticker):
    """Add our computed trend field to whatever Binance gave us."""
    ticker['trend'] = _compute_trend(ticker.get('priceChangePercent', '0'))
    return ticker


def get_all_tickers():
    """
    Return all 24hr tickers, pulling from cache when possible.
    Cache expires every 30 seconds (CACHE_TTL_MARKET) since prices change fast.
    """
    cached = cache.get(CACHE_KEY_ALL)
    if cached is not None:
        logger.debug('Cache HIT: all tickers')
        return cached

    logger.debug('Cache MISS: fetching all tickers from Binance')
    data = _fetch_with_timing(BINANCE_TICKER_URL)

    if data is None:
        return []

    enriched = [_enrich_ticker(t) for t in data]
    cache.set(CACHE_KEY_ALL, enriched, timeout=settings.CACHE_TTL_MARKET)
    return enriched


def get_ticker(symbol):
    """
    Return a single ticker by symbol (e.g. 'BTCUSDT').
    Cached separately from the full list so a single coin page
    doesn't blow away the whole list cache.
    """
    symbol = symbol.upper()
    cache_key = CACHE_KEY_SYMBOL.format(symbol=symbol)

    cached = cache.get(cache_key)
    if cached is not None:
        logger.debug('Cache HIT: ticker %s', symbol)
        return cached

    logger.debug('Cache MISS: fetching ticker %s from Binance', symbol)
    data = _fetch_with_timing(BINANCE_TICKER_URL, params={'symbol': symbol})

    if data is None:
        return None

    enriched = _enrich_ticker(data)
    cache.set(cache_key, enriched, timeout=settings.CACHE_TTL_MARKET)
    return enriched
