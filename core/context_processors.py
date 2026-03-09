from django.conf import settings

def firm_context(request):
    """Injects firm branding into every template automatically."""
    return {
        "FIRM_NAME":    settings.FIRM_NAME,
        "FIRM_TAGLINE": settings.FIRM_TAGLINE,
        "FIRM_EMAIL":   settings.FIRM_EMAIL,
        "FIRM_PHONE":   settings.FIRM_PHONE,
        "FIRM_ADDRESS": settings.FIRM_ADDRESS,
    }
