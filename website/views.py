from __future__ import annotations

import json
from pathlib import Path
from xml.etree import ElementTree

import requests
import stripe
from django.conf import settings
from django.http import Http404, HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import redirect
from django.templatetags.static import static
from django.urls import reverse
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.views.generic import DetailView, ListView, TemplateView, View

from website import agent_cost, mvp_cost
from website.games import catalogue
from website.models import BlogPost, StripeWebhookEvent

PORTFOLIO = json.loads((Path(__file__).parent / "data" / "portfolio.json").read_text())
PROJECTS = {
    entry["slug"]: entry
    for entry in PORTFOLIO
    if entry["section"] in ("active", "client")
}

# The day a page's own content last changed. Update the date with the content;
# search engines ignore dates that don't match what they find on the page.
PAGE_LASTMOD = {
    "home": "2026-12-26",
    "products": "2026-12-28",
    "services": "2027-01-02",
    "games": "2026-12-12",
    "research": "2027-01-02",
    "blog-list": "2026-12-27",
    "diamond-study": "2026-12-23",
    "ai-steering": "2026-12-29",
    "agent-cost": "2026-12-30",
    "mvp-cost": "2027-01-01",
    "redirect-generator": "2027-01-02",
    "jev-benchmark": "2026-09-29",
    "media-kit": "2026-12-23",
    "terms-of-service": "2026-11-18",
    "privacy-policy": "2026-12-30",
    "project-detail": "2026-12-28",
}


def _absolute_url(path: str) -> str:
    return f"{settings.SITE_URL}{path}"


def robots_txt(request: HttpRequest) -> HttpResponse:
    lines = [
        "User-agent: *",
        "Allow: /",
        "Disallow: /admin/",
        "Disallow: /api/",
        f"Sitemap: {_absolute_url(reverse('sitemap'))}",
    ]
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain")


def sitemap_xml(request: HttpRequest) -> HttpResponse:
    urlset = ElementTree.Element(
        "urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"
    )

    posts = list(BlogPost.objects.filter(is_published=True))
    latest_post = max((post.updated_at for post in posts), default=None)
    static_urls = [
        (
            reverse(name),
            latest_post.date().isoformat()
            if name == "blog-list" and latest_post
            else PAGE_LASTMOD[name],
            changefreq,
            priority,
        )
        for name, changefreq, priority in (
            ("home", "weekly", "1.0"),
            ("products", "weekly", "0.9"),
            ("services", "monthly", "0.9"),
            ("games", "weekly", "0.8"),
            ("research", "monthly", "0.7"),
            ("diamond-study", "monthly", "0.7"),
            ("blog-list", "weekly", "0.7"),
            ("ai-steering", "monthly", "0.7"),
            ("agent-cost", "monthly", "0.7"),
            ("mvp-cost", "monthly", "0.7"),
            ("redirect-generator", "monthly", "0.7"),
            ("jev-benchmark", "weekly", "0.7"),
            ("media-kit", "yearly", "0.3"),
            ("terms-of-service", "yearly", "0.3"),
            ("privacy-policy", "yearly", "0.3"),
        )
    ]
    static_urls.extend(
        (
            reverse("project-detail", args=[slug]),
            project.get("updated", PAGE_LASTMOD["project-detail"]),
            "monthly",
            "0.6",
        )
        for slug, project in PROJECTS.items()
    )
    for path, lastmod, changefreq, priority in static_urls:
        url = ElementTree.SubElement(urlset, "url")
        ElementTree.SubElement(url, "loc").text = _absolute_url(path)
        ElementTree.SubElement(url, "lastmod").text = lastmod
        ElementTree.SubElement(url, "changefreq").text = changefreq
        ElementTree.SubElement(url, "priority").text = priority

    for post in posts:
        url = ElementTree.SubElement(urlset, "url")
        ElementTree.SubElement(url, "loc").text = _absolute_url(
            reverse("blog-detail", kwargs={"slug": post.slug})
        )
        ElementTree.SubElement(url, "lastmod").text = post.updated_at.date().isoformat()
        ElementTree.SubElement(url, "changefreq").text = "monthly"
        ElementTree.SubElement(url, "priority").text = "0.6"

    xml_bytes = ElementTree.tostring(urlset, encoding="utf-8", xml_declaration=True)
    return HttpResponse(xml_bytes, content_type="application/xml")


class PortfolioView(TemplateView):
    def get_context_data(self, **kwargs: object) -> dict[str, object]:
        context = super().get_context_data(**kwargs)
        for section in ("active", "client", "research"):
            context[f"{section}_entries"] = [
                entry for entry in PORTFOLIO if entry["section"] == section
            ]
        return context


class HomePageView(TemplateView):
    template_name = "website/home.html"


def favicon(request: HttpRequest) -> HttpResponse:
    return redirect(static("images/brand/favicon.ico"))


class MediaKitView(TemplateView):
    template_name = "website/media_kit.html"


class ProductsView(PortfolioView):
    template_name = "website/products.html"

    def get_context_data(self, **kwargs):
        return super().get_context_data(games=catalogue().values(), **kwargs)


class ServicesView(TemplateView):
    template_name = "website/services.html"


class ProjectDetailView(TemplateView):
    template_name = "website/project_detail.html"

    def get_context_data(self, **kwargs):
        project = PROJECTS.get(kwargs["slug"])
        if project is None:
            raise Http404("Project not found")
        title, description = f"{project['name']}, built by LVTD", project["description"]
        if project["category"] == "Website build only":
            title = f"{project['name']} website, built by LVTD"
        else:
            description += f" Built by LVTD with {project['stack']}."
        return super().get_context_data(
            project=project,
            page_title=title,
            page_description=description,
            **kwargs,
        )


class ResearchView(PortfolioView):
    template_name = "website/research.html"


class DiamondStudyView(TemplateView):
    template_name = "website/diamond_study.html"
    extra_context = {
        "cuts": json.loads(
            (Path(__file__).parent / "data" / "diamond_study.json").read_text()
        ),
        "share_image": "images/blog/diamonds/cover.png",
        "share_image_alt": "Simulated round, hexagonal and oval diamond cuts",
    }


class AISteeringView(TemplateView):
    template_name = "website/ai_steering.html"

    def get_context_data(self, **kwargs: object) -> dict[str, object]:
        context = super().get_context_data(**kwargs)
        catalog_path = Path(__file__).parent / "data" / "ai_steering.json"
        context["catalog"] = json.loads(catalog_path.read_text())
        return context


class AgentCostView(TemplateView):
    template_name = "website/agent_cost.html"

    def get_context_data(self, **kwargs: object) -> dict[str, object]:
        example = agent_cost.example()
        return super().get_context_data(
            **example,
            run_cents=example["result"]["run"] * 100,
            double_steps=example["job"]["steps"] * 2,
            models_json=list(agent_cost.MODELS.values()),
            sources=agent_cost.PRICES["sources"],
            checked=agent_cost.PRICES_CHECKED,
            page_updated=PAGE_LASTMOD["agent-cost"],
            **kwargs,
        )


class MVPCostView(TemplateView):
    template_name = "website/mvp_cost.html"

    def get_context_data(self, **kwargs: object) -> dict[str, object]:
        return super().get_context_data(
            **mvp_cost.example(),
            rates_json=mvp_cost.RATES["rates"],
            sources=mvp_cost.RATES["sources"],
            prices=mvp_cost.RATES["prices"],
            companies=mvp_cost.RATES["companies"],
            checked=mvp_cost.RATES_CHECKED,
            page_updated=PAGE_LASTMOD["mvp-cost"],
            **kwargs,
        )


class RedirectGeneratorView(TemplateView):
    template_name = "website/redirect_generator.html"
    extra_context = {
        "example": json.loads(
            (Path(__file__).parent / "data" / "redirect_example.json").read_text()
        ),
        "page_updated": PAGE_LASTMOD["redirect-generator"],
    }


class BlogListView(ListView):
    extra_context = {
        "research_entries": [
            entry for entry in PORTFOLIO if entry["section"] == "research"
        ]
    }
    template_name = "website/blog_list.html"
    context_object_name = "posts"

    def get_queryset(self):
        return BlogPost.objects.filter(is_published=True)


# Only repository-owned templates can provide rich article markup.
REPOSITORY_ARTICLES = {
    "jev-ai-model-benchmark": "website/articles/jev_ai_model_benchmark.html",
    "seo-ai-agent-case-study": "website/articles/seo_ai_agent_case_study.html",
    "how-long-does-it-take-to-build-an-mvp": "website/articles/mvp_timelines.html",
    "aeo-audit-example": "website/articles/aeo_audit_example.html",
    "seo-audit-example": "website/articles/seo_audit_example.html",
    "mvp-scope-example": "website/articles/mvp_scope_example.html",
    "ai-automation-examples": "website/articles/ai_automation_examples.html",
    "ai-agent-mistakes": "website/articles/ai_agent_mistakes.html",
}


class BlogDetailView(DetailView):
    template_name = "website/blog_detail.html"
    context_object_name = "post"

    def get_template_names(self):
        if self.object.slug in REPOSITORY_ARTICLES:
            return [REPOSITORY_ARTICLES[self.object.slug]]
        return super().get_template_names()

    def get_queryset(self):
        return BlogPost.objects.filter(is_published=True)


class TermsOfServiceView(TemplateView):
    template_name = "website/terms.html"


class PrivacyPolicyView(TemplateView):
    template_name = "website/privacy.html"


@method_decorator(csrf_exempt, name="dispatch")
class StripeWebhookView(View):
    http_method_names = ["post"]

    def post(self, request: HttpRequest) -> HttpResponse:
        try:
            payload = json.loads(request.body.decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            return JsonResponse({"error": "invalid_payload"}, status=400)

        event_id = payload.get("id")
        if not event_id:
            return JsonResponse({"error": "missing_event_id"}, status=400)

        if StripeWebhookEvent.objects.filter(event_id=event_id).exists():
            return JsonResponse({"status": "already_processed"})

        if not settings.STRIPE_API_KEY:
            return JsonResponse({"error": "stripe_not_configured"}, status=500)

        stripe.api_key = settings.STRIPE_API_KEY
        stripe_account = settings.STRIPE_CONTEXT_ACCOUNT or None

        try:
            event = stripe.Event.retrieve(event_id, stripe_account=stripe_account)
        except Exception:
            return JsonResponse({"error": "stripe_event_fetch_failed"}, status=400)

        event_payload = self._stripe_mapping(event)
        event_type = event_payload.get("type") or getattr(event, "type", None)
        if event_type != "checkout.session.completed":
            StripeWebhookEvent.objects.create(event_id=event_id)
            return JsonResponse({"status": "ignored"})

        event_data = self._stripe_mapping(
            event_payload.get("data") or getattr(event, "data", {})
        )
        session = self._stripe_mapping(event_data.get("object"))

        if self._is_hosted_openclaw_deposit_session(session):
            customer_email = self._extract_customer_email(session)
            if not customer_email:
                return JsonResponse({"error": "missing_customer_email"}, status=400)

            if not self._send_hosted_openclaw_followup(customer_email):
                return JsonResponse({"error": "email_failed"}, status=502)

            StripeWebhookEvent.objects.create(event_id=event_id)
            return JsonResponse({"status": "sent"})

        if self._is_mvp_deposit_session(session):
            customer_email = self._extract_customer_email(session)
            if not customer_email:
                return JsonResponse({"error": "missing_customer_email"}, status=400)

            if not self._send_mvp_followup(customer_email):
                return JsonResponse({"error": "email_failed"}, status=502)

            StripeWebhookEvent.objects.create(event_id=event_id)
            return JsonResponse({"status": "sent"})

        StripeWebhookEvent.objects.create(event_id=event_id)
        return JsonResponse({"status": "ignored"})

    @staticmethod
    def _extract_customer_email(session: dict) -> str | None:
        return (session.get("customer_details") or {}).get("email") or session.get(
            "customer_email"
        )

    @staticmethod
    def _stripe_mapping(value) -> dict:
        if isinstance(value, dict):
            return value
        to_dict_recursive = getattr(value, "to_dict_recursive", None)
        if callable(to_dict_recursive):
            return to_dict_recursive()
        to_dict = getattr(value, "to_dict", None)
        if callable(to_dict):
            return to_dict()
        return {}

    @staticmethod
    def _is_hosted_openclaw_deposit_session(session: dict) -> bool:
        metadata = session.get("metadata") or {}
        expected_price_id = settings.HOSTED_OPENCLAW_DEPOSIT_PRICE_ID
        return (
            bool(expected_price_id)
            and metadata.get("flow") == "hosted_openclaw_deposit"
            and metadata.get("price_id") == expected_price_id
        )

    @staticmethod
    def _is_mvp_deposit_session(session: dict) -> bool:
        payment_link_id = settings.STRIPE_MVP_DEPOSIT_PAYMENT_LINK_ID
        return bool(payment_link_id) and session.get("payment_link") == payment_link_id

    @classmethod
    def _send_mvp_followup(cls, customer_email: str) -> bool:
        subject = "Thanks for choosing the MVP done-for-you service"
        body = (
            "Thanks for choosing the MVP done-for-you service! "
            "Reply with your project details, goals, and any timelines. "
            f"The final service price is {settings.MVP_FINAL_PRICE}."
        )
        return cls._send_mailgun_email(customer_email, subject, body)

    @classmethod
    def _send_hosted_openclaw_followup(cls, customer_email: str) -> bool:
        subject = "Thanks for your Hosted OpenClaw deposit"
        body = (
            "Thanks for your payment. Let's now discuss what exactly you want to "
            "achieve so we can get it as fast as possible.\n\n"
            "Reply with a short overview of your goals, timelines, and any existing "
            "infrastructure we should integrate with."
        )
        return cls._send_mailgun_email(customer_email, subject, body)

    @staticmethod
    def _send_mailgun_email(customer_email: str, subject: str, body: str) -> bool:
        if not settings.MAILGUN_API_KEY or not settings.MAILGUN_DOMAIN:
            return False
        if not settings.MAILGUN_FROM_EMAIL:
            return False

        response = requests.post(
            f"https://api.mailgun.net/v3/{settings.MAILGUN_DOMAIN}/messages",
            auth=("api", settings.MAILGUN_API_KEY),
            data={
                "from": settings.MAILGUN_FROM_EMAIL,
                "to": [customer_email],
                "subject": subject,
                "text": body,
                "h:Reply-To": settings.MAILGUN_REPLY_TO_EMAIL
                or settings.MAILGUN_FROM_EMAIL,
            },
            timeout=10,
        )

        return response.status_code < 300
