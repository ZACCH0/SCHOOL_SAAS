"""Public school addresses: a path now, a subdomain when a domain exists.

Every school's public site lives at ``/schools/<slug>/``, which works on
localhost and on the current Render address. Once the owner buys a domain and
sets ``PUBLIC_BASE_DOMAIN`` (e.g. ``skulmark.com``), the host
``<slug>.skulmark.com`` is rewritten to the same internal path, so the same
views and templates serve it with no change. In development
``<slug>.localhost`` does the same, so the subdomain path can be tested for
free.

Only one label in front of the base domain is a school (``a.b.example.com``
is not) and reserved names (``www``, ``admin``, ...) are never treated as
schools. A rewritten slug that does not exist simply falls into the normal
404 from the public view.
"""

from django.conf import settings

RESERVED_SUBDOMAINS = frozenset(
    {
        "www", "admin", "api", "app", "static", "media", "assets",
        "health", "mail", "dashboard",
    }
)

# Platform routes that must keep working on a school subdomain and are never
# turned into public-site paths (login on a subdomain, health checks, files).
KEEP_PREFIXES = (
    "/static/", "/media/", "/admin/", "/accounts/", "/api/", "/health/",
    "/schools/", "/website/",
)


def _single_label(hostname, suffix):
    if not hostname.endswith(suffix):
        return None
    prefix = hostname[: -len(suffix)]
    if not prefix or "." in prefix or prefix in RESERVED_SUBDOMAINS:
        return None
    return prefix


def school_slug_from_host(host):
    """The school slug a host is for, or None when it is not a school subdomain."""
    hostname = host.split(":")[0].lower().rstrip(".")
    base = (getattr(settings, "PUBLIC_BASE_DOMAIN", "") or "").strip().lower().strip(".")
    if base:
        slug = _single_label(hostname, "." + base)
        if slug:
            return slug
    if settings.DEBUG:
        return _single_label(hostname, ".localhost")
    return None


class PublicSubdomainMiddleware:
    """Serves ``<slug>.<base-domain>`` with the public pages under /schools/<slug>/."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.public_school_slug = school_slug_from_host(request.get_host())
        if request.public_school_slug and not request.path_info.startswith(KEEP_PREFIXES):
            request.path_info = f"/schools/{request.public_school_slug}{request.path_info}"
        return self.get_response(request)
