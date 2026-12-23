from __future__ import annotations

from django.conf import settings
from django.http import HttpRequest

SHARE_IMAGES = {
    "products": ("lvtd-products.png", "LVTD Products"),
    "services": ("lvtd-services.png", "LVTD Services"),
    "blog-list": ("lvtd-blog.png", "LVTD Blog"),
    "blog-detail": ("lvtd-blog.png", "LVTD Blog"),
}


def seo(request: HttpRequest) -> dict[str, str]:
    site_url = settings.SITE_URL
    image, alt = SHARE_IMAGES.get(
        request.resolver_match.url_name if request.resolver_match else None,
        ("lvtd-social.png", "LVTD - Independent software studio"),
    )
    return {
        "share_image": f"images/brand/{image}",
        "share_image_alt": alt,
        "site_url": site_url,
        "canonical_url": f"{site_url}{request.path}",
        "posthog_token": settings.POSTHOG_PROJECT_TOKEN,
        "posthog_host": settings.POSTHOG_HOST,
    }
