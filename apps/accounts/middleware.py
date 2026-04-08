import logging
import time

logger = logging.getLogger(__name__)


class RequestTimingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start = time.time()
        response = self.get_response(request)
        duration = time.time() - start
        logger.info(
            "%s %s — %.3fs (%d)",
            request.method,
            request.path,
            duration,
            response.status_code,
        )
        return response
