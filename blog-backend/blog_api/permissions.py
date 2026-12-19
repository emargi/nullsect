"""Access control for the public read API.

The blog API is meant to be consumed only by our own frontend, which talks
to it through a same-origin proxy that injects a server-side key. Two gates:

1. A shared API key (`X-API-Key`) that never ships to the browser.
2. An Origin/Referer check so other websites cannot call the API from a
   browser even if they somehow learn the key.

Neither gate stops a determined `curl` from a server that has the key. That
is unavoidable for any publicly reachable endpoint; what this does stop is
the realistic threat: other sites embedding or scraping our API.
"""

import hmac

from django.conf import settings
from rest_framework.permissions import BasePermission


def _origin_allowed(request):
    """Reject browser calls from origins we did not authorize.

    Server-to-server calls (our proxy) send no Origin header and pass.
    """
    allowed = {o.rstrip("/") for o in settings.CORS_ALLOWED_ORIGINS}
    origin = request.headers.get("Origin")
    if origin:
        return origin.rstrip("/") in allowed
    referer = request.headers.get("Referer")
    if referer:
        # Referer is a full URL; compare its scheme+host+port.
        from urllib.parse import urlsplit

        parts = urlsplit(referer)
        base = f"{parts.scheme}://{parts.netloc}"
        return base.rstrip("/") in allowed
    return True


class HasAPIKey(BasePermission):
    """Require a matching X-API-Key header and an authorized origin."""

    message = "API key missing or invalid."

    def has_permission(self, request, view):
        expected = getattr(settings, "BLOG_API_KEY", "")
        if not expected:
            # Fail closed: no key configured means the API is not usable.
            self.message = "API access is not configured on the server."
            return False

        supplied = request.headers.get("X-API-Key", "")
        if not hmac.compare_digest(supplied, expected):
            return False

        if not _origin_allowed(request):
            self.message = "Origin not allowed."
            return False

        return True