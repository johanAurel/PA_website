"""
SubdomainMiddleware
Reads the Host header and routes to investor or worker portal URLconfs.
In local dev set INVESTOR_SUBDOMAIN=investor, WORKER_SUBDOMAIN=worker
and use http://investor.localhost:8000/ etc.
"""
from django.conf import settings
from django.urls import set_urlconf

class SubdomainMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        host = request.get_host().split(":")[0].lower()
        parts = host.split(".")
        subdomain = parts[0] if len(parts) > 1 else ""

        request.subdomain = subdomain

        if subdomain == settings.INVESTOR_SUBDOMAIN:
            set_urlconf("investor_portal.urls")
        elif subdomain == settings.WORKER_SUBDOMAIN:
            set_urlconf("worker_portal.urls")
        else:
            set_urlconf("public.urls")

        response = self.get_response(request)
        set_urlconf(None)
        return response
