import logging

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from . import services

logger = logging.getLogger(__name__)


class CoinListView(APIView):
    """
    Returns all 24hr tickers from Binance.
    Supports ?search=BTC to filter by symbol substring.
    Data is cached for 30 seconds so we're not hammering Binance on every request.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        search = request.query_params.get('search', '').upper()
        tickers = services.get_all_tickers()

        if not tickers:
            return Response(
                {'error': True, 'message': 'Unable to fetch market data. Try again shortly.'},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        if search:
            tickers = [t for t in tickers if search in t.get('symbol', '')]

        return Response({
            'count': len(tickers),
            'results': tickers,
        })


class CoinDetailView(APIView):
    """
    Returns 24hr ticker data for a single symbol, e.g. /api/market/coins/BTCUSDT/
    Also includes a server-computed 'trend' field (UP / DOWN / NEUTRAL).
    """
    permission_classes = [IsAuthenticated]

    def get(self, request, symbol):
        ticker = services.get_ticker(symbol)

        if ticker is None:
            return Response(
                {
                    'error': True,
                    'message': f'Symbol "{symbol.upper()}" not found or market data unavailable.',
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        return Response(ticker)
