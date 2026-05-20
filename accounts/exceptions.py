import logging

from rest_framework.views import exception_handler as drf_exception_handler
from rest_framework.response import Response
from rest_framework import status

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    """
    Makes sure every error that comes out of the API looks the same.
    The default DRF handler returns different shapes depending on the error type,
    which is annoying for frontend devs to deal with. This wraps everything into:
    { "error": true, "code": 4xx, "message": "...", "detail": {...} }
    """
    response = drf_exception_handler(exc, context)

    if response is not None:
        original_data = response.data

        # Pull a readable message from the error data
        if isinstance(original_data, dict):
            message = original_data.get('detail', '')
            if not message:
                # Fall back to the first field error if there's no 'detail' key
                first_key = next(iter(original_data), None)
                if first_key:
                    val = original_data[first_key]
                    message = val[0] if isinstance(val, list) else str(val)
        elif isinstance(original_data, list):
            message = original_data[0] if original_data else 'Validation error.'
        else:
            message = str(original_data)

        response.data = {
            'error': True,
            'code': response.status_code,
            'message': str(message),
            'detail': original_data,
        }
    else:
        # Something unexpected blew up — return a clean JSON 500 instead of Django's HTML error page
        logger.exception('Unhandled exception in API view: %s', str(exc))
        response = Response(
            {
                'error': True,
                'code': 500,
                'message': 'An unexpected server error occurred.',
                'detail': {},
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    return response
