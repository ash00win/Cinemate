import logging

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

from apps.movies.services.tmdb_client import TMDBError

logger = logging.getLogger(__name__)


def cinemate_exception_handler(exc, context):
    """
    One place where an unhandled exception becomes a response.

    This replaces the try/except that was copy-pasted into all thirteen movie
    views, each of which returned ``{"error": str(error)}`` with a 500 — leaking
    internal exception text to the browser and reporting an upstream outage as
    our own fault.
    """
    if isinstance(exc, TMDBError):
        return Response(
            {"error": exc.message},
            # 502, not 500: the failure is upstream, and it tells a monitoring
            # tool not to page whoever owns this service.
            status=status.HTTP_502_BAD_GATEWAY,
        )

    response = drf_exception_handler(exc, context)

    if response is None:
        # DRF does not recognise it, so it is a genuine bug in our code. Log the
        # traceback for us, and tell the caller nothing beyond "it broke".
        view = context.get("view")

        logger.exception("Unhandled exception in %s", view.__class__.__name__)

        return Response(
            {"error": "Something went wrong. Please try again."},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    return response
