import logging
import json
import requests

from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from . import services

logger = logging.getLogger(__name__)

# Binance klines endpoint for OHLCV candlestick data
BINANCE_KLINES_URL = 'https://api.binance.com/api/v3/klines'


@login_required
def coin_list_view(request):
    search = request.GET.get('search', '').upper()
    tickers = services.get_all_tickers()

    if search:
        tickers = [t for t in tickers if search in t.get('symbol', '')]

    return render(request, 'market/coin_list.html', {
        'tickers': tickers[:100],  # cap at 100 so the template doesn't choke on 3000+ rows
        'total': len(tickers),
        'search': search,
    })


@login_required
def coin_detail_view(request, symbol):
    ticker = services.get_ticker(symbol)
    if not ticker:
        return render(request, 'market/coin_not_found.html', {'symbol': symbol}, status=404)

    # Pull 7 days of hourly candles so the chart has enough data to be useful
    chart_data = []
    try:
        resp = requests.get(
            BINANCE_KLINES_URL,
            params={'symbol': symbol.upper(), 'interval': '1h', 'limit': 168},
            timeout=10,
        )
        if resp.ok:
            raw = resp.json()
            # Binance kline format: [open_time, open, high, low, close, volume, ...]
            chart_data = [
                {
                    'time': row[0],
                    'open': float(row[1]),
                    'high': float(row[2]),
                    'low': float(row[3]),
                    'close': float(row[4]),
                    'volume': float(row[5]),
                }
                for row in raw
            ]
    except Exception as e:
        logger.warning('Failed to fetch klines for %s: %s', symbol, e)

    stats = [
        ('Open Price', ticker.get('openPrice', '—')),
        ('High (24h)', ticker.get('highPrice', '—')),
        ('Low (24h)', ticker.get('lowPrice', '—')),
        ('Volume', ticker.get('volume', '—')),
        ('Quote Volume', ticker.get('quoteVolume', '—')),
        ('Weighted Avg', ticker.get('weightedAvgPrice', '—')),
        ('Prev Close', ticker.get('prevClosePrice', '—')),
        ('Trades', ticker.get('count', '—')),
    ]

    return render(request, 'market/coin_detail.html', {
        'ticker': ticker,
        'symbol': symbol.upper(),
        'chart_data_json': json.dumps(chart_data),
        'stats': stats,
    })
