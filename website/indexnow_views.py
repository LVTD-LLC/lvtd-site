"""Public IndexNow ownership proof and deployment marker (not credentials)."""

from django.conf import settings
from django.http import HttpRequest, HttpResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

KEY = "339b540394c0e71ee143eba716ae241ffda88b98dc07b5543dda61e801abb0d9"


@never_cache
@require_safe
def ownership_key(request: HttpRequest) -> HttpResponse:
    return HttpResponse(f"{KEY}\n", content_type="text/plain; charset=utf-8")


@never_cache
@require_safe
def deployment_revision(request: HttpRequest) -> HttpResponse:
    marker = settings.BASE_DIR / "deployment-revision.txt"
    revision = marker.read_text().strip() if marker.exists() else "development"
    return HttpResponse(f"{revision}\n", content_type="text/plain; charset=utf-8")
