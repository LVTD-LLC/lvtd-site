import csv
import json
import re
import shutil
import subprocess
import unittest
from collections import Counter
from datetime import datetime, timedelta
from struct import unpack
from types import SimpleNamespace
from unittest.mock import Mock, patch
from zipfile import ZipFile

import stripe
from django.conf import settings
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.utils.html import escape

from website import agent_cost, mvp_cost, views
from website.models import BlogPost

JEV_URL = "/blog/jev-ai-model-benchmark/"


class HomePageTests(TestCase):
    def test_homepage_links_to_collections_and_contact(self):
        response = self.client.get(reverse("home"))
        for route in ("products", "services", "blog-list"):
            self.assertContains(response, f'href="{reverse(route)}"', count=2)
        self.assertContains(response, "mailto:rasul@lvtd.dev")
        self.assertNotContains(response, "deposit")
        self.assertNotContains(response, "OpenClaw")
        self.assertNotContains(response, "buy.stripe.com")

    @override_settings(SITE_URL="https://lvtd.test")
    def test_homepage_links_to_finished_work(self):
        response = self.client.get(reverse("home"))
        for path in (
            reverse("blog-detail", args=["seo-ai-agent-case-study"]),
            reverse("blog-detail", args=["how-long-does-it-take-to-build-an-mvp"]),
            reverse("blog-detail", args=["mvp-scope-example"]),
            reverse("blog-detail", args=["aeo-audit-example"]),
            reverse("project-detail", args=["meliora-advisory"]),
        ):
            with self.subTest(path=path):
                self.assertContains(response, f'href="{path}"', count=1)
                self.assertEqual(self.client.get(path).status_code, 200)
        self.assertContains(response, '"@type": "Organization"', count=1)
        self.assertContains(response, '"@type": "WebSite"', count=1)
        self.assertContains(response, '"url": "https://lvtd.test/"')

    @patch("website.views.catalogue")
    def test_products_combines_apps_games_and_client_work(self, catalogue):
        catalogue.return_value = {"demo": {"title": "Demo game", "slug": "demo"}}
        response = self.client.get(reverse("products"))
        self.assertContains(response, 'href="/demo/"')
        self.assertContains(response, "Meliora Advisory")
        self.assertContains(response, "Drape")
        self.assertNotContains(response, "Jev Benchmark")

    @patch("website.views.catalogue", return_value={})
    def test_products_still_works_without_the_arcade(self, catalogue):
        response = self.client.get(reverse("products"))
        self.assertContains(response, "temporarily unavailable")
        self.assertContains(response, "Drape")

    def test_services_and_product_discovery(self):
        response = self.client.get(reverse("services"))
        for phrase in (
            "Autonomous AI systems",
            "MVP",
            "production app",
            "SEO &amp; AEO",
            "search engines and AI assistants",
            "mailto:rasul@lvtd.dev",
        ):
            self.assertContains(response, phrase)
        sitemap = self.client.get(reverse("sitemap"))
        for route in ("products", "services"):
            self.assertContains(sitemap, reverse(route) + "</loc>")

    def test_homepage_has_legal_links(self) -> None:
        client = Client()
        response = client.get(reverse("home"))

        self.assertContains(response, reverse("terms-of-service"))
        self.assertContains(response, reverse("privacy-policy"))
        self.assertContains(response, "Terms")
        self.assertContains(response, "Privacy")

    def test_shared_navigation_marks_current_section(self) -> None:
        for route, label in (
            ("products", "Products"),
            ("services", "Services"),
            ("blog-list", "Blog"),
        ):
            with self.subTest(route=route):
                response = self.client.get(reverse(route))
                self.assertContains(response, 'aria-label="Primary navigation"')
                self.assertContains(response, f'aria-current="page">{label}</a>')
                self.assertContains(
                    response, 'name="color-scheme" content="only light"'
                )
                self.assertContains(response, 'href="#main-content"')

    @override_settings(SITE_URL="https://lvtd.test")
    def test_homepage_has_shared_seo_metadata(self) -> None:
        client = Client()
        response = client.get(reverse("home"))

        self.assertContains(
            response,
            '<link rel="canonical" href="https://lvtd.test/" />',
            html=True,
        )
        self.assertContains(response, 'property="og:title"')
        self.assertContains(response, 'property="og:image"')
        self.assertContains(response, 'name="twitter:image"')
        self.assertContains(response, 'rel="icon"')
        self.assertContains(response, 'name="twitter:card"')
        self.assertContains(response, 'type="application/ld+json"')
        self.assertContains(response, '"logo": "https://lvtd.test/static/')


class MediaKitTests(TestCase):
    @override_settings(SITE_URL="https://lvtd.test")
    @patch("website.views.catalogue", return_value={})
    def test_share_cards(self, catalogue):
        for route, image in (
            ("home", "social"),
            ("products", "products"),
            ("services", "services"),
            ("blog-list", "blog"),
        ):
            with self.subTest(route=route):
                response = self.client.get(reverse(route))
                url = f"https://lvtd.test/static/images/brand/lvtd-{image}.png"
                self.assertContains(response, f'property="og:image" content="{url}"')
                self.assertContains(response, f'name="twitter:image" content="{url}"')
                self.assertContains(
                    response, 'property="og:image:width" content="1200"'
                )
                self.assertContains(
                    response, 'property="og:image:height" content="630"'
                )
                self.assertContains(
                    response, 'name="twitter:card" content="summary_large_image"'
                )

    def test_brand_and_downloads(self):
        home = self.client.get("/")
        for name in ("lvtd.svg", "lvtd-fire-heart.svg", "apple-touch-icon.png"):
            self.assertContains(home, f"/static/images/brand/{name}")
        self.assertRedirects(
            self.client.get("/favicon.ico"),
            "/static/images/brand/favicon.ico",
            fetch_redirect_response=False,
        )
        url = reverse("media-kit")
        self.assertContains(home, f'href="{url}"')
        self.assertContains(self.client.get(reverse("sitemap")), url + "</loc>")
        page = self.client.get(url)
        self.assertContains(page, 'download="lvtd-media-kit.zip"')
        brand = settings.BASE_DIR / "static/images/brand"
        with ZipFile(brand / "lvtd-media-kit.zip") as kit:
            for name in kit.namelist():
                self.assertEqual(kit.read(name), (brand / name).read_bytes())
            for name, dimensions in (
                ("social", (1200, 630)),
                ("products", (1200, 630)),
                ("services", (1200, 630)),
                ("blog", (1200, 630)),
                ("avatar", (1024, 1024)),
                ("square", (1080, 1080)),
                ("x-header", (1500, 500)),
                ("linkedin-header", (1584, 396)),
            ):
                file = f"lvtd-{name}.png"
                self.assertContains(page, f'download="{file}"')
                self.assertEqual(unpack(">II", kit.read(file)[16:24]), dimensions)


class ProjectsPageTests(TestCase):
    def test_projects_catalog(self):
        response = self.client.get(reverse("products"))
        self.assertNotContains(response, "archive")
        self.assertNotContains(response, "ReviewGate")
        self.assertNotContains(response, "Jev Benchmark")
        self.assertContains(response, 'href="#client-work"')
        client_projects = response.context["client_entries"]
        self.assertIn("Meliora Advisory", [entry["name"] for entry in client_projects])
        self.assertContains(response, "LVTD does not own or operate the business.")
        self.assertNotContains(response, "https://meliora-advisory.com/")
        self.assertNotContains(response, "https://github.com/LVTD-LLC/pgsandbox")

    def test_old_projects_page_moves_to_products(self):
        response = self.client.get("/projects/?ref=old")
        self.assertRedirects(response, "/products/?ref=old", status_code=301)
        self.assertNotContains(self.client.get(reverse("sitemap")), "/projects/</loc>")

    @override_settings(SITE_URL="https://lvtd.test")
    def test_each_listed_project_has_a_unique_profile_and_outbound_links(self):
        index = self.client.get(reverse("products"))
        entries = index.context["active_entries"] + index.context["client_entries"]
        self.assertEqual(len(entries), len({entry["slug"] for entry in entries}))
        sitemap = self.client.get(reverse("sitemap"))
        for entry in entries:
            with self.subTest(project=entry["name"]):
                url = reverse("project-detail", args=[entry["slug"]])
                self.assertContains(index, f'href="{url}"', count=1)
                self.assertContains(sitemap, f"<loc>https://lvtd.test{url}</loc>")
                detail = self.client.get(url)
                self.assertContains(detail, entry["name"])
                self.assertEqual(
                    detail.context["project"]["overview"], entry["overview"]
                )
                self.assertContains(detail, escape(entry["overview"]))
                self.assertContains(
                    detail, f'rel="canonical" href="https://lvtd.test{url}"'
                )
                self.assertContains(detail, 'aria-current="location">Products</a>')
                for link in entry["links"]:
                    target = link.get("url") or reverse(link["route"])
                    self.assertContains(detail, f'href="{escape(target)}"')

    def test_profiles_show_how_each_project_is_built(self):
        page = self.client.get(reverse("products"))
        for entry in page.context["active_entries"] + page.context["client_entries"]:
            with self.subTest(project=entry["name"]):
                detail = self.client.get(
                    reverse("project-detail", args=[entry["slug"]])
                )
                self.assertContains(detail, escape(entry["how"]))
                self.assertContains(detail, escape(entry["stack"]))
                self.assertContains(detail, "built by LVTD</title>")
                self.assertContains(detail, f'<a href="{reverse("services")}">')
                for post in entry.get("related", []):
                    url = reverse("blog-detail", args=[post["slug"]])
                    self.assertContains(detail, f'href="{url}"', count=1)
                    self.assertEqual(self.client.get(url).status_code, 200)

    def test_website_builds_do_not_claim_the_business(self):
        detail = self.client.get(reverse("project-detail", args=["meliora-advisory"]))
        self.assertContains(detail, "Meliora Advisory website, built by LVTD</title>")
        self.assertContains(detail, "LVTD does not own or operate the business.")
        self.assertNotContains(detail, "Built by LVTD with")

    def test_products_open_their_profiles(self):
        page = self.client.get(reverse("products"))
        for slug in ("shiprust", "tastefulkit", "drape"):
            self.assertContains(page, f'href="/projects/{slug}/"')
        self.assertNotContains(page, "https://shiprust.com/")

    def test_unlisted_project_profiles_return_404(self):
        for slug in ("unknown-project", "archive", "reviewgate", "jev-benchmark"):
            self.assertEqual(self.client.get(f"/projects/{slug}/").status_code, 404)


class ResearchPageTests(TestCase):
    @override_settings(SITE_URL="https://lvtd.test")
    def test_research_catalog(self) -> None:
        response = self.client.get(reverse("research"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'class="directory"', count=1)
        self.assertContains(response, ">Jev Benchmark</a>")
        self.assertContains(response, ">AI Steering</a>")
        self.assertContains(response, f'href="{reverse("jev-benchmark")}"')
        self.assertContains(response, f'href="{reverse("ai-steering")}"')
        self.assertNotContains(response, "LVTD-LLC/ai-steering")
        self.assertContains(response, "https://github.com/LVTD-LLC/lvtd-site")
        self.assertContains(response, "https://lvtd.test/research/")
        blog = self.client.get(reverse("blog-list"))
        for route in ("jev-benchmark", "ai-steering"):
            self.assertContains(blog, reverse(route))
        self.assertContains(
            self.client.get(reverse("sitemap")),
            "<loc>https://lvtd.test/research/</loc>",
        )


class CanonicalRedirectTests(TestCase):
    @override_settings(
        SITE_URL="https://lvtd.test",
        CANONICAL_HOST_REDIRECT_ENABLED=True,
    )
    def test_redirects_www_to_canonical_host(self) -> None:
        client = Client()
        response = client.get(
            "/blog/?utm_source=test",
            HTTP_HOST="www.lvtd.test",
            secure=True,
        )

        self.assertEqual(response.status_code, 308)
        self.assertEqual(
            response["Location"], "https://lvtd.test/blog/?utm_source=test"
        )

    @override_settings(
        SITE_URL="https://lvtd.test",
        CANONICAL_HOST_REDIRECT_ENABLED=True,
    )
    def test_redirects_http_to_canonical_scheme(self) -> None:
        client = Client()
        response = client.get("/", HTTP_HOST="lvtd.test")

        self.assertEqual(response.status_code, 308)
        self.assertEqual(response["Location"], "https://lvtd.test/")

    @override_settings(
        SITE_URL="https://lvtd.test",
        CANONICAL_HOST_REDIRECT_ENABLED=True,
        ALLOWED_HOSTS=["lvtd.test", "testserver"],
    )
    def test_allows_canonical_host_and_scheme(self) -> None:
        client = Client()
        response = client.get("/", HTTP_HOST="lvtd.test", secure=True)

        self.assertEqual(response.status_code, 200)

    @override_settings(
        SITE_URL="https://lvtd.test",
        CANONICAL_HOST_REDIRECT_ENABLED=True,
        ALLOWED_HOSTS=["lvtd.test", "testserver"],
    )
    def test_allows_canonical_host_with_default_port(self) -> None:
        client = Client()
        response = client.get("/", HTTP_HOST="lvtd.test:443", secure=True)

        self.assertEqual(response.status_code, 200)

    @override_settings(
        SITE_URL="https://lvtd.test",
        CANONICAL_HOST_REDIRECT_ENABLED=True,
        ALLOWED_HOSTS=["lvtd.test", "testserver"],
    )
    def test_allows_wsgi_fallback_with_default_port(self) -> None:
        client = Client()
        response = client.get(
            "/",
            secure=True,
            SERVER_NAME="lvtd.test",
            SERVER_PORT="443",
        )

        self.assertEqual(response.status_code, 200)

    @override_settings(
        SITE_URL="https://lvtd.test",
        CANONICAL_HOST_REDIRECT_ENABLED=True,
    )
    def test_redirects_malformed_host_port_to_canonical_url(self) -> None:
        client = Client()
        response = client.get(
            "/?utm_source=test",
            HTTP_HOST="lvtd.test:notaport",
            secure=True,
        )

        self.assertEqual(response.status_code, 308)
        self.assertEqual(response["Location"], "https://lvtd.test/?utm_source=test")


class CrawlEndpointTests(TestCase):
    @override_settings(SITE_URL="https://lvtd.test")
    def test_robots_txt_allows_public_site_and_points_to_sitemap(self) -> None:
        client = Client()
        response = client.get(reverse("robots"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "text/plain")
        content = response.content.decode()
        self.assertIn("User-agent: *", content)
        self.assertIn("Allow: /", content)
        self.assertIn("Disallow: /admin/", content)
        self.assertIn("Disallow: /api/", content)
        self.assertIn("Sitemap: https://lvtd.test/sitemap.xml", content)

    @override_settings(SITE_URL="https://lvtd.test")
    def test_sitemap_includes_public_indexable_urls_only(self) -> None:
        published_post = BlogPost.objects.create(
            title="Shipping with confidence",
            slug="shipping-with-confidence",
            summary="How we ship faster with fewer incidents.",
            body="This is the post body.",
        )
        BlogPost.objects.create(
            title="Draft post",
            slug="draft-post",
            summary="This is still in draft.",
            body="Draft body.",
            is_published=False,
        )

        client = Client()
        response = client.get(reverse("sitemap"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/xml")
        content = response.content.decode()
        self.assertTrue(content.startswith("<?xml version='1.0' encoding='utf-8'?>"))
        self.assertIn("<loc>https://lvtd.test/</loc>", content)
        self.assertIn("<loc>https://lvtd.test/blog/</loc>", content)
        self.assertIn("<loc>https://lvtd.test/products/</loc>", content)
        self.assertNotIn("hosted-openclaw", content)
        self.assertIn("<loc>https://lvtd.test/tos/</loc>", content)
        self.assertIn("<loc>https://lvtd.test/privacy/</loc>", content)
        self.assertIn(
            f"<loc>https://lvtd.test/blog/{published_post.slug}/</loc>", content
        )
        self.assertIn("<lastmod>", content)
        self.assertNotIn("draft-post", content)
        self.assertNotIn("checkout", content)
        self.assertNotIn("api/stripe", content)


class PageDateTests(TestCase):
    def lastmod(self, path):
        content = self.client.get(reverse("sitemap")).content.decode()
        return re.search(
            rf"<loc>[^<]*{re.escape(path)}</loc><lastmod>([^<]+)<", content
        )[1]

    def test_legal_pages_show_the_date_in_the_sitemap(self):
        for route in ("terms-of-service", "privacy-policy"):
            path = reverse(route)
            day = datetime.fromisoformat(self.lastmod(path))
            self.assertContains(
                self.client.get(path), f"Last updated {day:%B} {day.day}, {day.year}."
            )

    def test_blog_index_date_follows_the_newest_post(self):
        post = BlogPost.objects.create(title="New", slug="new", summary="S", body="B")
        self.assertEqual(self.lastmod("/blog/"), post.updated_at.date().isoformat())


class StudioIdentityTests(TestCase):
    def test_key_pages_name_the_studio_and_its_founder(self):
        home = self.client.get(reverse("home"))
        self.assertContains(home, "LVTD builds apps, websites")
        self.assertContains(home, '"url": "https://www.rasulkireev.com/"')
        services = self.client.get(reverse("services"))
        self.assertContains(services, "LVTD is an independent software studio run by")
        self.assertContains(services, 'href="https://www.rasulkireev.com/"')


class IndexNowEndpointTests(TestCase):
    def test_key_and_revision_are_public_plain_text(self) -> None:
        key = self.client.get("/indexnow-key.txt")
        revision = self.client.get("/deployment.txt")

        self.assertRegex(key.content.decode().strip(), r"^[a-zA-Z0-9-]{8,128}$")
        self.assertEqual(revision.content.decode().strip(), "development")
        for response in (key, revision):
            self.assertEqual(response["Content-Type"], "text/plain; charset=utf-8")
            self.assertIn("no-store", response["Cache-Control"])


class LegalPagesTests(TestCase):
    @override_settings(SITE_URL="https://lvtd.test")
    def test_terms_of_service_page_loads(self) -> None:
        client = Client()
        response = client.get(reverse("terms-of-service"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Terms of Service")
        self.assertContains(response, "Last updated")
        self.assertContains(response, "Deposits, Payments, and Refunds")
        self.assertContains(response, "Work Product and Intellectual Property")
        self.assertContains(response, '"@type": "WebPage"')
        self.assertContains(
            response,
            '<link rel="canonical" href="https://lvtd.test/tos/" />',
            html=True,
        )

    @override_settings(SITE_URL="https://lvtd.test")
    def test_privacy_policy_page_loads(self) -> None:
        client = Client()
        response = client.get(reverse("privacy-policy"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Privacy Policy")
        self.assertContains(response, "Last updated")
        self.assertContains(response, "Plausible Analytics")
        self.assertContains(response, "PostHog")
        self.assertContains(response, "Sentry")
        self.assertContains(response, "Mailgun")
        self.assertContains(response, '"@type": "WebPage"')
        self.assertContains(
            response,
            '<link rel="canonical" href="https://lvtd.test/privacy/" />',
            html=True,
        )


class BlogPagesTests(TestCase):
    def setUp(self) -> None:
        self.published_post = BlogPost.objects.create(
            title="Shipping with confidence",
            slug="shipping-with-confidence",
            summary="How we ship faster with fewer incidents.",
            body="This is the post body.",
        )
        BlogPost.objects.create(
            title="Draft post",
            slug="draft-post",
            summary="This is still in draft.",
            body="Draft body.",
            is_published=False,
        )

    def test_blog_index_lists_published_posts_only(self) -> None:
        client = Client()
        response = client.get(reverse("blog-list"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Shipping with confidence")
        self.assertNotContains(response, "Draft post")
        self.assertContains(
            response,
            reverse("blog-detail", kwargs={"slug": self.published_post.slug}),
        )

    def test_blog_detail_loads_for_published_post(self) -> None:
        client = Client()
        response = client.get(
            reverse("blog-detail", kwargs={"slug": self.published_post.slug})
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Shipping with confidence")
        self.assertContains(response, "How we ship faster with fewer incidents.")
        self.assertContains(response, "This is the post body.")
        self.assertContains(response, '"@type": "Article"')

    def test_blog_detail_404_for_draft_post(self) -> None:
        client = Client()
        response = client.get(reverse("blog-detail", kwargs={"slug": "draft-post"}))

        self.assertEqual(response.status_code, 404)


class RetiredOfferTests(TestCase):
    def test_offer_and_checkout_are_removed(self):
        self.assertEqual(self.client.get("/services/hosted-openclaw/").status_code, 404)
        self.assertEqual(
            self.client.post("/services/hosted-openclaw/checkout/").status_code, 404
        )
        self.assertNotContains(self.client.get("/blog/what-lvtd-builds/"), "OpenClaw")


class StripeWebhookTests(TestCase):
    def _post_webhook(self, payload: dict) -> int:
        client = Client()
        response = client.post(
            reverse("stripe-webhook"),
            data=json.dumps(payload),
            content_type="application/json",
        )
        return response.status_code

    @override_settings(
        STRIPE_API_KEY="sk_test",
        STRIPE_CONTEXT_ACCOUNT="",
        STRIPE_MVP_DEPOSIT_PAYMENT_LINK_ID="plink_123",
        MAILGUN_API_KEY="mg_key",
        MAILGUN_DOMAIN="mg.example.com",
        MAILGUN_FROM_EMAIL="hello@example.com",
        MAILGUN_REPLY_TO_EMAIL="reply@example.com",
        MVP_FINAL_PRICE="$5,000",
    )
    @patch("website.views.requests.post")
    @patch("website.views.stripe.Event.retrieve")
    def test_webhook_sends_email_once(
        self, mock_retrieve: Mock, mock_post: Mock
    ) -> None:
        session = {
            "payment_link": "plink_123",
            "customer_details": {"email": "buyer@example.com"},
        }
        mock_retrieve.return_value = stripe.Event.construct_from(
            {
                "id": "evt_1",
                "type": "checkout.session.completed",
                "data": {"object": session},
            },
            "sk_test",
        )
        mock_post.return_value = SimpleNamespace(status_code=200)

        status_code = self._post_webhook({"id": "evt_1"})
        self.assertEqual(status_code, 200)
        self.assertEqual(mock_post.call_count, 1)

        status_code = self._post_webhook({"id": "evt_1"})
        self.assertEqual(status_code, 200)
        self.assertEqual(mock_post.call_count, 1)

    @override_settings(
        STRIPE_API_KEY="sk_test",
        HOSTED_OPENCLAW_DEPOSIT_PRICE_ID="price_hosted_openclaw",
        MAILGUN_API_KEY="mg_key",
        MAILGUN_DOMAIN="mg.example.com",
        MAILGUN_FROM_EMAIL="hello@example.com",
        MAILGUN_REPLY_TO_EMAIL="reply@example.com",
    )
    @patch("website.views.requests.post")
    @patch("website.views.stripe.Event.retrieve")
    def test_webhook_sends_hosted_openclaw_followup(
        self, mock_retrieve: Mock, mock_post: Mock
    ) -> None:
        session = {
            "metadata": {
                "flow": "hosted_openclaw_deposit",
                "price_id": "price_hosted_openclaw",
            },
            "customer_details": {"email": "payer@example.com"},
        }
        mock_retrieve.return_value = SimpleNamespace(
            type="checkout.session.completed",
            data={"object": session},
        )
        mock_post.return_value = SimpleNamespace(status_code=200)

        status_code = self._post_webhook({"id": "evt_hosted_1"})
        self.assertEqual(status_code, 200)
        self.assertEqual(mock_post.call_count, 1)
        self.assertEqual(
            mock_post.call_args.kwargs["data"]["subject"],
            "Thanks for your Hosted OpenClaw deposit",
        )
        self.assertIn(
            "Let's now discuss what exactly you want to achieve",
            mock_post.call_args.kwargs["data"]["text"],
        )

        status_code = self._post_webhook({"id": "evt_hosted_1"})
        self.assertEqual(status_code, 200)
        self.assertEqual(mock_post.call_count, 1)

    @override_settings(
        STRIPE_API_KEY="sk_test",
        STRIPE_MVP_DEPOSIT_PAYMENT_LINK_ID="plink_123",
        MAILGUN_API_KEY="mg_key",
        MAILGUN_DOMAIN="mg.example.com",
        MAILGUN_FROM_EMAIL="hello@example.com",
    )
    @patch("website.views.requests.post")
    @patch("website.views.stripe.Event.retrieve")
    def test_webhook_ignores_non_matching_payment_link(
        self, mock_retrieve: Mock, mock_post: Mock
    ) -> None:
        session = {
            "payment_link": "plink_other",
            "customer_details": {"email": "buyer@example.com"},
        }
        mock_retrieve.return_value = SimpleNamespace(
            type="checkout.session.completed",
            data={"object": session},
        )
        mock_post.return_value = SimpleNamespace(status_code=200)

        status_code = self._post_webhook({"id": "evt_2"})
        self.assertEqual(status_code, 200)
        self.assertEqual(mock_post.call_count, 0)

    @override_settings(
        STRIPE_API_KEY="sk_test",
        STRIPE_MVP_DEPOSIT_PAYMENT_LINK_ID="",
        MAILGUN_API_KEY="mg_key",
        MAILGUN_DOMAIN="mg.example.com",
        MAILGUN_FROM_EMAIL="hello@example.com",
    )
    @patch("website.views.requests.post")
    @patch("website.views.stripe.Event.retrieve")
    def test_webhook_does_not_fallback_to_matching_amount(
        self, mock_retrieve: Mock, mock_post: Mock
    ) -> None:
        session = {
            "amount_total": 10000,
            "currency": "usd",
            "customer_email": "buyer@example.com",
        }
        mock_retrieve.return_value = SimpleNamespace(
            type="checkout.session.completed",
            data={"object": session},
        )
        mock_post.return_value = SimpleNamespace(status_code=200)

        status_code = self._post_webhook({"id": "evt_3"})
        self.assertEqual(status_code, 200)
        self.assertEqual(mock_post.call_count, 0)

    @override_settings(
        STRIPE_API_KEY="sk_test",
        HOSTED_OPENCLAW_DEPOSIT_PRICE_ID="price_hosted_openclaw",
        MAILGUN_API_KEY="mg_key",
        MAILGUN_DOMAIN="mg.example.com",
        MAILGUN_FROM_EMAIL="hello@example.com",
    )
    @patch("website.views.requests.post")
    @patch("website.views.stripe.Event.retrieve")
    def test_webhook_ignores_hosted_flow_with_wrong_price(
        self, mock_retrieve: Mock, mock_post: Mock
    ) -> None:
        mock_retrieve.return_value = SimpleNamespace(
            type="checkout.session.completed",
            data={
                "object": {
                    "metadata": {
                        "flow": "hosted_openclaw_deposit",
                        "price_id": "price_another_product",
                    },
                    "customer_details": {"email": "buyer@example.com"},
                }
            },
        )

        status_code = self._post_webhook({"id": "evt_wrong_hosted_price"})

        self.assertEqual(status_code, 200)
        self.assertEqual(mock_post.call_count, 0)


class AISteeringTests(TestCase):
    @override_settings(SITE_URL="https://lvtd.test")
    def test_catalog_preserves_guides_and_links(self):
        response = self.client.get(reverse("ai-steering"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'href="https://lvtd.test/ai-steering"')
        self.assertContains(response, '"@type":"CollectionPage"')
        sections = response.context["catalog"]["sections"]
        self.assertEqual(sum(len(s["resources"]) for s in sections), 11)
        for section in sections:
            for resource in section["resources"]:
                self.assertContains(response, f'id="{resource["slug"]}"')
                self.assertContains(response, resource["name"])
                for link in resource["usefulResources"] + resource["greatExamples"]:
                    self.assertContains(response, link["href"])
        self.assertNotContains(response, "LVTD-LLC/ai-steering")
        self.assertNotContains(response, "https://ai-steering.lvtd.dev")

    def test_guide_lists_what_each_agent_reads(self):
        response = self.client.get(reverse("ai-steering"))
        self.assertContains(
            response, "<title>AI Steering Files: What Each Coding Agent Reads | LVTD"
        )
        for agent in (
            "Claude Code",
            "Codex",
            "Kiro",
            "GitHub Copilot cloud agent",
            "Cursor",
            "Gemini CLI",
        ):
            self.assertContains(response, f">{agent}</a></th>")
        self.assertContains(response, '"dateModified":"2026-12-29"')
        self.assertContains(self.client.get(reverse("services")), 'href="/ai-steering"')

    def test_slash_variant_redirects_to_canonical_path(self):
        self.assertRedirects(
            self.client.get("/ai-steering/?ref=old"),
            "/ai-steering?ref=old",
            status_code=301,
        )

    @override_settings(SITE_URL="https://lvtd.test")
    def test_catalog_is_discoverable(self):
        self.assertContains(self.client.get(reverse("research")), 'href="/ai-steering"')
        self.assertContains(
            self.client.get(reverse("sitemap")),
            "<loc>https://lvtd.test/ai-steering</loc>",
        )


class SeoAgentArticleTests(TestCase):
    url = "/blog/seo-ai-agent-case-study/"

    def test_article_is_discoverable_and_credited_to_the_studio(self):
        response = self.client.get(self.url)
        self.assertTemplateUsed(
            response, "website/articles/seo_ai_agent_case_study.html"
        )
        self.assertContains(response, "&middot; LVTD</p>")
        self.assertNotContains(response, "&middot; Rasul Kireev")
        for source in ("blog-list", "sitemap", "services"):
            self.assertContains(self.client.get(reverse(source)), self.url)

    def test_structured_data_is_valid_and_names_the_studio_as_author(self):
        for url, author in ((self.url, "LVTD"), (JEV_URL, "Rasul Kireev")):
            blocks = re.findall(
                r'<script type="application/ld\+json">(.*?)</script>',
                self.client.get(url).content.decode(),
                re.S,
            )
            article = next(
                data for data in map(json.loads, blocks) if data["@type"] == "Article"
            )
            self.assertEqual(article["author"]["name"], author)

    def test_published_counts_match_the_downloadable_data(self):
        path = settings.BASE_DIR / "static/data/seo-agent-pull-requests.csv"
        with path.open(newline="") as source:
            rows = list(csv.DictReader(source))
        content = self.client.get(self.url).content.decode()
        tested = sum(row["test_file_changed"] == "yes" for row in rows)
        self.assertEqual(len({row["url"] for row in rows}), len(rows))
        self.assertIn(f"<strong>{len(rows)}</strong>", content)
        self.assertIn(f"<strong>{tested}</strong>", content)
        published = re.findall(
            r"<div class=\"jr-row-label\"><span>.*?</span><strong>(\d+)<", content
        )
        counts = Counter(row["repository"] for row in rows)
        self.assertEqual(
            list(map(int, published)), sorted(counts.values(), reverse=True)
        )

    def test_section_links_have_targets(self):
        content = self.client.get(self.url).content.decode()
        targets = re.findall(r'href="#([\w-]+)"', content)
        self.assertIn("tools", targets)
        for target in targets:
            self.assertIn(f'id="{target}"', content)

    def test_skill_file_is_valid_and_linked(self):
        text = (settings.BASE_DIR / "static/data/seo-change-skill.md").read_text()
        _, frontmatter, body = text.split("---\n", 2)
        fields = dict(line.split(": ", 1) for line in frontmatter.splitlines())
        self.assertEqual(set(fields), {"name", "description"})
        self.assertIn("never merge", body)
        response = self.client.get(self.url)
        self.assertContains(response, "data/seo-change-skill.md")
        self.assertContains(response, f".claude/skills/{fields['name']}/SKILL.md")
        self.assertContains(response, "a skill file to try.")
        for source in (reverse("ai-steering"), AutomationExamplesArticleTests.url):
            self.assertContains(self.client.get(source), f"{self.url}#skill")


class MvpTimelineArticleTests(TestCase):
    url = "/blog/how-long-does-it-take-to-build-an-mvp/"

    def test_article_is_discoverable_and_credited_to_the_studio(self):
        response = self.client.get(self.url)
        self.assertTemplateUsed(response, "website/articles/mvp_timelines.html")
        self.assertContains(response, "The first versions were ready within two days.")
        self.assertContains(response, "&middot; LVTD</p>")
        for source in ("blog-list", "sitemap", "services"):
            self.assertContains(self.client.get(reverse(source)), self.url)

    def test_section_links_have_targets(self):
        content = self.client.get(self.url).content.decode()
        targets = re.findall(r'href="#([\w-]+)"', content)
        self.assertIn("timelines", targets)
        for target in targets:
            self.assertIn(f'id="{target}"', content)

    def test_published_figures_match_the_downloadable_data(self):
        path = settings.BASE_DIR / "static/data/mvp-timelines.csv"
        with path.open(newline="") as source:
            rows = list(csv.DictReader(source))
        content = self.client.get(self.url).content.decode()

        def day(row, column):
            start, end = (
                datetime.fromisoformat(row[name]).date()
                for name in ("first_commit_utc", column)
            )
            return (end - start) // timedelta(days=1)

        changes = [
            (row["product"], str(day(row, "first_big_change_utc"))) for row in rows
        ]
        published = re.findall(
            r'<div class="jr-row-label"><span>(.*?)</span><strong>Day (\d+)<', content
        )
        self.assertEqual(published, changes)
        live = [day(row, "first_version_utc") for row in rows]
        self.assertIn(f"Day {min(live)} to {max(live)}<", content)
        self.assertIn(f"Day {changes[-1][1]} to {changes[0][1]}<", content)
        before = sum(int(row["merged_prs_by_first_version"]) for row in rows)
        total = sum(int(row["merged_prs_first_30_days"]) for row in rows)
        self.assertIn(f"<strong>{total - before} of {total}</strong>", content)
        for row in rows:
            self.assertIn(row["first_version_evidence"], content)
            self.assertIn(row["first_big_change_evidence"], content)


class AutomationExamplesArticleTests(TestCase):
    url = "/blog/ai-automation-examples/"

    def test_article_is_discoverable_and_credited_to_the_studio(self):
        response = self.client.get(self.url)
        self.assertTemplateUsed(
            response, "website/articles/ai_automation_examples.html"
        )
        self.assertContains(response, "&middot; LVTD</p>")
        for source in ("blog-list", "sitemap", "services"):
            self.assertContains(self.client.get(reverse(source)), self.url)
        case_study = self.client.get("/blog/seo-ai-agent-case-study/")
        self.assertContains(case_study, self.url)

    def test_section_links_have_targets(self):
        content = self.client.get(self.url).content.decode()
        targets = re.findall(r'href="#([\w-]+)"', content)
        self.assertIn("first-job", targets)
        for target in targets:
            self.assertIn(f'id="{target}"', content)

    def test_review_counts_match_the_download(self):
        path = settings.BASE_DIR / "static/data/ai-code-review-record.csv"
        with path.open() as file:
            rows = list(csv.DictReader(file))
        self.assertEqual(len({row["review_url"] for row in rows}), len(rows))
        top = sum(row["latest_score_out_of_5"] == "5" for row in rows)
        content = self.client.get(self.url).content.decode()
        for count in (len(rows), top, len(rows) - top):
            self.assertIn(f"<strong>{count}</strong>", content)
        repositories = len({row["repository"] for row in rows})
        self.assertIn(f"on {repositories} of our public code repositories", content)


class AgentMistakesArticleTests(TestCase):
    url = "/blog/ai-agent-mistakes/"

    def rows(self):
        path = settings.BASE_DIR / "static/data/ai-agent-mistakes.csv"
        with path.open(newline="") as file:
            return list(csv.DictReader(file))

    def test_article_is_discoverable_and_credited_to_the_studio(self):
        response = self.client.get(self.url)
        self.assertTemplateUsed(response, "website/articles/ai_agent_mistakes.html")
        self.assertContains(response, "&middot; LVTD</p>")
        for source in ("blog-list", "sitemap", "services"):
            self.assertContains(self.client.get(reverse(source)), self.url)
        examples = self.client.get(AutomationExamplesArticleTests.url)
        self.assertContains(examples, self.url)

    def test_section_links_have_targets(self):
        content = self.client.get(self.url).content.decode()
        targets = re.findall(r'href="#([\w-]+)"', content)
        self.assertIn("ask", targets)
        for target in targets:
            self.assertIn(f'id="{target}"', content)

    def test_published_counts_match_the_download(self):
        rows = self.rows()
        content = self.client.get(self.url).content.decode()
        hours = [float(row["hours_between"]) for row in rows]
        quick, slow = sum(h < 1 for h in hours), sum(h >= 24 for h in hours)
        for count in (len(rows), quick, slow):
            self.assertIn(f"<strong>{count}</strong>", content)
        self.assertIn(
            f"came from {len({r['shipped_in'] for r in rows})} changes", content
        )
        self.assertIn(f"in {len({r['project'] for r in rows})} public code", content)

        table = content.split('id="by-kind"')[1].split("</tbody>")[0]
        for kind in {row["kind"] for row in rows}:
            times = [float(r["hours_between"]) for r in rows if r["kind"] == kind]
            quick = sum(time < 1 for time in times)
            slow = sum(time >= 24 for time in times)
            cells = (len(times), quick, len(times) - quick - slow, slow)
            expected = "".join(f"<td>{cell}</td>" for cell in cells)
            self.assertIn(f"{kind}</th>{expected}", table)

        for label, noticed in (
            ("Looking at the live site", "Check of the live page"),
            ("A second read", "Second read or fact-check"),
            ("Real use or an outside tool", "Real use or outside tool"),
            ("Not recorded", "Not stated"),
        ):
            count = sum(row["how_it_was_noticed"] == noticed for row in rows)
            self.assertIn(f"{label}: {count}.", content)

    def test_linked_fixes_are_in_the_download(self):
        content = self.client.get(self.url).content.decode()
        fixes = {row["fixed_in"] for row in self.rows()}
        links = set(re.findall(r'href="(https://github\.com/[^"]+/pull/\d+)"', content))
        self.assertGreater(len(links), 10)
        self.assertLessEqual(links, fixes)


class MvpScopeArticleTests(TestCase):
    url = "/blog/mvp-scope-example/"

    def test_article_is_discoverable_and_credited_to_the_studio(self):
        response = self.client.get(self.url)
        self.assertTemplateUsed(response, "website/articles/mvp_scope_example.html")
        self.assertContains(response, "&middot; LVTD</p>")
        for source in ("blog-list", "sitemap", "services"):
            self.assertContains(self.client.get(reverse(source)), self.url)
        self.assertContains(self.client.get(MvpTimelineArticleTests.url), self.url)

    def test_section_links_have_targets(self):
        content = self.client.get(self.url).content.decode()
        targets = re.findall(r'href="#([\w-]+)"', content)
        self.assertIn("template", targets)
        for target in targets:
            self.assertIn(f'id="{target}"', content)

    def test_published_counts_match_the_lists(self):
        content = self.client.get(self.url).content.decode()
        items = content.split('id="scope-items"')[1].split("</ul>")[0]
        labels = re.findall(r'<span class="jr-task-name">(.*?)</span>', items)
        kept = labels.count("Kept")
        self.assertEqual((len(labels), kept), (10, 6))
        self.assertIn(f"<strong>{kept} of {len(labels)}</strong>", content)
        self.assertIn(
            f"<strong>{len(labels) - kept} of {len(labels)}</strong>", content
        )
        deferred = content.split('id="deferred-items"')[1].split("</ul>")[0]
        self.assertEqual(deferred.count("<li>"), 6)

    def test_download_asks_the_same_questions(self):
        path = settings.BASE_DIR / "static/data/mvp-scope-template.txt"
        questions = re.findall(r"^\d\. (.+)$", path.read_text(), re.MULTILINE)
        content = self.client.get(self.url).content.decode()
        section = content.split('id="template"')[1].split("</ol>")[0]
        published = re.findall(r"<li><strong>(.*?)</strong>", section)
        self.assertEqual([title.upper() for title in published], questions)


class SeoAuditArticleTests(TestCase):
    url = "/blog/seo-audit-example/"

    def rows(self):
        path = settings.BASE_DIR / "static/data/seo-audit-example.csv"
        with path.open(newline="") as source:
            return list(csv.DictReader(source))

    def test_article_is_discoverable_and_credited_to_the_studio(self):
        response = self.client.get(self.url)
        self.assertTemplateUsed(response, "website/articles/seo_audit_example.html")
        self.assertContains(response, "&middot; LVTD</p>")
        for source in ("blog-list", "sitemap", "services"):
            self.assertContains(self.client.get(reverse(source)), self.url)
        for slug in ("aeo-audit-example", "seo-ai-agent-case-study"):
            page = self.client.get(reverse("blog-detail", args=[slug]))
            self.assertContains(page, self.url)

    def test_section_links_have_targets(self):
        content = self.client.get(self.url).content.decode()
        targets = re.findall(r'href="#([\w-]+)"', content)
        self.assertIn("report", targets)
        for target in targets:
            self.assertIn(f'id="{target}"', content)

    def test_published_report_matches_the_download(self):
        rows = self.rows()
        content = self.client.get(self.url).content.decode()
        section = content.split('id="report"')[1].split('id="left-alone"')[0]
        groups = section.split("<h3>")[1:]
        by_priority = [
            [row for row in rows if row["priority"].startswith(f"{number} - ")]
            for number in (1, 2, 3)
        ]
        self.assertEqual([len(group) for group in by_priority], [6, 7, 5])
        for group, expected in zip(groups, by_priority, strict=True):
            items = re.findall(r"<li>(.*?)</li>", group, re.DOTALL)
            self.assertEqual(len(items), len(expected))
            for item, row in zip(items, expected, strict=True):
                self.assertIn(f'href="{row["evidence"]}"', item)
                self.assertIn(row["website"], item)
        self.assertEqual(len({row["website"] for row in rows}), 8)
        self.assertEqual([int(row["number"]) for row in rows], list(range(1, 19)))
        for row in rows:
            self.assertNotIn(None, row)  # An unquoted comma adds a column.
            self.assertEqual(row["your_result"], "")


class AeoAuditArticleTests(TestCase):
    url = "/blog/aeo-audit-example/"

    def test_article_is_discoverable_and_credited_to_the_studio(self):
        response = self.client.get(self.url)
        self.assertTemplateUsed(response, "website/articles/aeo_audit_example.html")
        self.assertContains(response, "&middot; LVTD</p>")
        for source in ("blog-list", "sitemap", "services"):
            self.assertContains(self.client.get(reverse(source)), self.url)

    def test_section_links_have_targets(self):
        content = self.client.get(self.url).content.decode()
        targets = re.findall(r'href="#([\w-]+)"', content)
        self.assertIn("problems", targets)
        for target in targets:
            self.assertIn(f'id="{target}"', content)

    def test_published_counts_match_the_downloadable_report(self):
        path = settings.BASE_DIR / "static/data/aeo-audit-example.csv"
        with path.open(newline="") as source:
            rows = list(csv.DictReader(source))
        problems = [row for row in rows if row["result"] == "Problem"]
        fixed = [row for row in problems if row["what_we_did"].startswith("Fixed")]
        self.assertEqual((len(rows), len(problems), len(fixed)), (15, 9, 7))
        content = self.client.get(self.url).content.decode()
        self.assertIn("It has all 15 checks", content)
        self.assertIn("<strong>nine problems</strong>", content)
        section = content.split('id="problems"')[1].split('id="questions"')[0]
        self.assertEqual(section.count("<li>"), len(problems))
        self.assertEqual(
            section.split("<h3>Still open</h3>")[0].count("<li>"), len(fixed)
        )
        for row in rows:
            self.assertNotIn(None, row)  # An unquoted comma adds a column.
            self.assertEqual(row["your_result"], "")


class JevArticleTests(TestCase):
    def test_seeded_article_is_discoverable_and_uses_trusted_markup(self):
        post = BlogPost.objects.get(slug="jev-ai-model-benchmark")
        url = reverse("blog-detail", kwargs={"slug": post.slug})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response, "website/articles/jev_ai_model_benchmark.html"
        )
        self.assertContains(response, '<figure class="jev-chart">')
        self.assertNotContains(response, post.body)
        for source in ("blog-list", "sitemap", "jev-benchmark"):
            self.assertContains(self.client.get(reverse(source)), url)
        post.is_published = False
        post.save()
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_plain_text_blog_body_remains_escaped(self):
        post = BlogPost.objects.create(
            title="Plain text",
            slug="plain-text",
            summary="Summary",
            body='<script>alert("unsafe")</script>',
        )
        response = self.client.get(reverse("blog-detail", kwargs={"slug": post.slug}))
        self.assertNotContains(response, post.body)
        self.assertContains(response, "&lt;script&gt;")

    def test_repo_article_admin_rejects_body_and_slug_edits(self):
        from django.contrib.admin.sites import AdminSite
        from django.test import RequestFactory

        from website.admin import BlogPostAdmin

        post = BlogPost.objects.get(slug="jev-ai-model-benchmark")
        original_body, original_slug = post.body, post.slug
        admin = BlogPostAdmin(BlogPost, AdminSite())
        request = RequestFactory().get("/admin/")
        form_class = admin.get_form(request, post)
        self.assertNotIn("body", form_class.base_fields)
        self.assertNotIn("slug", form_class.base_fields)
        self.assertEqual(admin.get_prepopulated_fields(request, post), {})
        self.assertIn("pull request", admin.article_source(post))
        form = form_class(
            data={
                "title": post.title,
                "summary": post.summary,
                "published_at_0": "2026-09-28",
                "published_at_1": "16:30:00",
                "is_published": "on",
                "body": "Forged edit",
                "slug": "changed",
            },
            instance=post,
        )
        self.assertTrue(form.is_valid(), form.errors)
        form.save()
        post.refresh_from_db()
        self.assertEqual(post.body, original_body)
        self.assertEqual(post.slug, original_slug)
        ordinary = BlogPost(title="Other", slug="other", body="Editable")
        self.assertIn("body", admin.get_form(request, ordinary).base_fields)

    def test_updated_article_has_dedicated_social_image(self):
        response = self.client.get("/blog/jev-ai-model-benchmark/")
        self.assertContains(response, "2,436 comparisons")
        self.assertContains(
            response, 'name="twitter:card" content="summary_large_image"'
        )
        self.assertContains(
            response, "images/blog/jev-ai-model-benchmark-og.png", count=2
        )
        self.assertContains(response, 'property="og:image"', count=1)
        self.assertContains(response, 'name="twitter:image"', count=1)
        self.assertContains(response, "18:59 UTC")
        self.assertNotContains(self.client.get("/"), "jev-ai-model-benchmark-og.png")

    def test_reader_rewrite_metadata_preserves_independent_edits(self):
        from importlib import import_module
        from types import SimpleNamespace

        from django.apps import apps

        migration = import_module("website.migrations.0006_jev_reader_first")
        editor = SimpleNamespace(connection=SimpleNamespace(alias="default"))
        post = BlogPost.objects.get(slug=migration.SLUG)
        post.title = "An independently edited title"
        post.summary = migration.OLD_SUMMARY
        post.save()
        migration.rewrite_metadata(apps, editor)
        post.refresh_from_db()
        self.assertEqual(post.title, "An independently edited title")
        self.assertEqual(post.summary, migration.NEW_SUMMARY)
        post.title = migration.OLD_TITLE
        post.summary = "An independently edited summary"
        post.save()
        migration.rewrite_metadata(apps, editor)
        post.refresh_from_db()
        self.assertEqual(post.title, migration.NEW_TITLE)
        self.assertEqual(post.summary, "An independently edited summary")
        migration.reverse_metadata(apps, editor)
        post.refresh_from_db()
        self.assertEqual(post.title, migration.OLD_TITLE)
        self.assertEqual(post.summary, "An independently edited summary")


class AnalyticsTests(TestCase):
    @override_settings(POSTHOG_PROJECT_TOKEN="")
    def test_pages_do_not_load_the_retired_analytics_script(self):
        self.assertNotContains(self.client.get(reverse("home")), "plausible")

    def test_analytics_is_off_without_a_token(self):
        self.assertNotContains(self.client.get(reverse("home")), "js/analytics.js")

    @override_settings(POSTHOG_PROJECT_TOKEN="phc_test")
    def test_analytics_loads_with_a_token(self):
        response = self.client.get(reverse("home"))
        self.assertContains(response, "js/analytics.js")
        self.assertContains(response, 'data-token="phc_test"')


@override_settings(SITE_URL="https://lvtd.test")
class DiamondStudyTests(TestCase):
    def test_blog_research_and_sitemap_link_to_the_same_study(self):
        path = reverse("diamond-study")
        self.assertEqual(path, "/blog/diamond-cut-study/")
        for route in ("blog-list", "research"):
            index = self.client.get(reverse(route))
            self.assertContains(index, f'href="{path}"', count=1)
            self.assertContains(index, "https://github.com/LVTD-LLC/diamond-optics")
        self.assertContains(
            self.client.get(reverse("sitemap")),
            f"<loc>https://lvtd.test{path}</loc>",
            count=1,
        )

    def test_study_includes_data_without_javascript_and_links_to_evidence(self):
        url = reverse("diamond-study")
        response = self.client.get(url)
        self.assertContains(response, f'rel="canonical" href="https://lvtd.test{url}"')
        self.assertContains(response, "images/blog/diamonds/cover.png", count=3)
        self.assertContains(response, 'aria-current="location">Blog')
        self.assertContains(response, "92.41%")
        self.assertContains(response, "0.3172")
        self.assertContains(response, "PROOFS.md")
        self.assertContains(response, "diamond-study.js")
        scripts = re.findall(
            r'<script type="application/ld\+json">(.*?)</script>',
            response.content.decode(),
            re.S,
        )
        self.assertEqual(json.loads(scripts[-1])["url"], f"https://lvtd.test{url}")
        cuts = response.context["cuts"]
        self.assertEqual(len(cuts), 8)
        for cut in cuts:
            self.assertContains(response, f"/results/{cut['id']}-facets.csv")
            self.assertContains(response, f"/results/{cut['id']}.obj")
            for key in ("still", "studio", "dome"):
                self.assertTrue((settings.BASE_DIR / "static" / cut[key]).is_file())

    def test_optics_examples_and_collapsed_methods(self):
        html = self.client.get(reverse("diamond-study")).content.decode()
        notes = html.split('<details class="diamond-notes">')[1].split("</details>")[0]
        self.assertIn("Methods, formulas and verification", notes)
        self.assertIn("Cut specifications", notes)
        self.assertIn("PROOFS.md", notes)
        self.assertEqual(
            html.count('class="diamond-eq"'), notes.count('class="diamond-eq"')
        )
        self.assertIn('id="pavilion"', html)
        self.assertIn('data-mesh="/static/images/blog/diamonds/round13.json"', html)
        self.assertEqual(html.count('<col class="cut-label">'), 2)
        for name in ("reference", "thirteen", "fifteen"):
            for shadow in (12, 20):
                self.assertIn(f"/{name}-{shadow}.webp", html)
        for name in ("sixteen", "hexagon"):
            for frame in ("before", "after", "change"):
                self.assertIn(f"/{name}-{frame}.webp", html)
        for asset in set(re.findall(r'/static/(images/blog/diamonds/[^"]+)', html)):
            self.assertTrue((settings.BASE_DIR / "static" / asset).is_file(), asset)


class AgentCostCalculatorTests(TestCase):
    def test_run_cost_matches_a_calculation_by_hand(self):
        model = {"prices": {"input": 2, "write": 2.5, "read": 0.1, "output": 10}}
        job = {"steps": 3, "start": 1000, "added": 100, "written": 50}
        # Text sent: 1,000 + 1,150 + 1,300. New: 1,000 + 150 + 150. Written: 150.
        self.assertAlmostEqual(
            agent_cost.run_cost(model, job, cache=False), (3450 * 2 + 150 * 10) / 1e6
        )
        self.assertAlmostEqual(
            agent_cost.run_cost(model, job),
            (1300 * 2.5 + 2150 * 0.1 + 150 * 10) / 1e6,
        )

    def test_long_requests_use_the_higher_prices(self):
        model = agent_cost.MODELS["claude-haiku-5-5"]
        job = {"steps": 2, "start": 100_000, "added": 0, "written": 1}
        # The first request is exactly at the limit, the second is one token over.
        self.assertAlmostEqual(
            agent_cost.run_cost(model, job, cache=False),
            (100_000 * 0.10 + 0.50 + 100_001 * 0.50 + 2.50) / 1e6,
        )

    def test_month_counts_people_and_the_break_even_point(self):
        job = {**agent_cost.EXAMPLE, "runs": 60, "hand": 10, "check": 1}
        result = agent_cost.month(0.5, {**job, "redo": 10, "rate": 60, "fixed": 30})
        self.assertAlmostEqual(result["by_hand"], 600)
        self.assertAlmostEqual(result["agent"], 30 + 60 + 60 + 30)
        self.assertAlmostEqual(result["break_even"], (600 - 30 - 60 - 30) / 60)
        idle = agent_cost.month(0.5, {**job, "runs": 0})
        self.assertIsNone(idle["break_even"])

    @unittest.skipUnless(shutil.which("node"), "Node.js is not installed")
    def test_browser_script_agrees_with_the_server(self):
        script = settings.BASE_DIR / "static" / "js" / "agent-cost.js"
        jobs = [
            agent_cost.EXAMPLE,
            {**agent_cost.EXAMPLE, "steps": 300, "added": 4000},
            {**agent_cost.EXAMPLE, "steps": 1, "start": 0, "check": 0.5},
            {**agent_cost.EXAMPLE, "runs": 0},
        ]
        models = list(agent_cost.MODELS.values())
        code = (
            "const c = require(process.argv[1]);"
            "const [models, jobs] = JSON.parse(process.argv[2]);"
            "console.log(JSON.stringify(models.flatMap((m) => jobs.flatMap((j) =>"
            " [true, false].map((cache) => c.month(c.runCost(m, j, cache), j))))));"
        )
        browser = json.loads(
            subprocess.run(
                ["node", "-e", code, str(script), json.dumps([models, jobs])],
                check=True,
                capture_output=True,
                text=True,
            ).stdout
        )
        server = [
            agent_cost.month(agent_cost.run_cost(model, job, cache), job)
            for model in models
            for job in jobs
            for cache in (True, False)
        ]
        self.assertEqual(len(browser), len(server))
        for ours, theirs in zip(server, browser, strict=True):
            self.assertEqual(ours.keys(), theirs.keys())
            for key, value in ours.items():
                if value is None:
                    self.assertIsNone(theirs[key])
                else:
                    self.assertAlmostEqual(value, theirs[key], places=6)

    @override_settings(SITE_URL="https://lvtd.test")
    def test_page_works_without_javascript_and_has_valid_data(self):
        response = self.client.get(reverse("agent-cost"))
        self.assertContains(
            response,
            '<link rel="canonical" '
            'href="https://lvtd.test/ai-agent-cost-calculator/" />',
        )
        result = agent_cost.example()["result"]
        self.assertContains(response, f'data-out="agent">${result["agent"]:,.2f}<')
        blocks = [
            json.loads(block)
            for block in re.findall(
                r'<script type="application/ld\+json">(.*?)</script>',
                response.content.decode(),
                re.S,
            )
        ]
        self.assertEqual(
            [block["@type"] for block in blocks],
            ["Organization", "WebApplication", "BreadcrumbList"],
        )
        for model in agent_cost.MODELS.values():
            self.assertContains(response, f'data-out="cached-{model["id"]}"')

    def test_calculator_is_discoverable(self):
        url = reverse("agent-cost")
        for page in (
            reverse("services"),
            reverse("research"),
            reverse("blog-list"),
            reverse("blog-detail", args=["ai-automation-examples"]),
            reverse("sitemap"),
        ):
            self.assertContains(self.client.get(page), url)


class MVPCostCalculatorTests(TestCase):
    def test_estimate_matches_a_calculation_by_hand(self):
        result = mvp_cost.estimate(
            {
                "first_days": 10,
                "later_days": 4,
                "rate": 100,
                "hours": 8,
                "extra": 50,
                "changes": 1,
                "fixed": 20,
            }
        )
        self.assertEqual(
            result,
            {
                "build": 8000,
                "extra": 4000,
                "changes": 9600,
                "running": 240,
                "first_version": 12000,
                "total": 21840,
                "later": 4800,
                "days": 15,
            },
        )

    @unittest.skipUnless(shutil.which("node"), "Node.js is not installed")
    def test_browser_script_agrees_with_the_server(self):
        script = settings.BASE_DIR / "static" / "js" / "mvp-cost.js"
        jobs = [
            mvp_cost.EXAMPLE,
            {**mvp_cost.EXAMPLE, "extra": 0, "rate": 82.5},
            {**mvp_cost.EXAMPLE, "first_days": 0, "later_days": 0.5},
            dict.fromkeys(mvp_cost.EXAMPLE, 0),
        ]
        code = (
            "const c = require(process.argv[1]);"
            "console.log(JSON.stringify(JSON.parse(process.argv[2]).map(c.estimate)));"
        )
        browser = json.loads(
            subprocess.run(
                ["node", "-e", code, str(script), json.dumps(jobs)],
                check=True,
                capture_output=True,
                text=True,
            ).stdout
        )
        for job, theirs in zip(jobs, browser, strict=True):
            ours = mvp_cost.estimate(job)
            self.assertEqual(ours.keys(), theirs.keys())
            for key, value in ours.items():
                self.assertAlmostEqual(value, theirs[key], places=6)

    def test_hosting_example_is_the_sum_of_the_listed_prices(self):
        self.assertEqual(mvp_cost.EXAMPLE["fixed"], 7 + 19 + 15)
        middle = next(r for r in mvp_cost.RATES["rates"] if r["id"] == "middle")
        self.assertEqual(mvp_cost.EXAMPLE["rate"], middle["hourly"])

    @override_settings(SITE_URL="https://lvtd.test")
    def test_page_works_without_javascript_and_has_valid_data(self):
        response = self.client.get(reverse("mvp-cost"))
        self.assertContains(
            response,
            '<link rel="canonical" href="https://lvtd.test/mvp-cost-calculator/" />',
        )
        result = mvp_cost.example()["result"]
        self.assertContains(response, f'data-out="total">${result["total"]:,.0f}<')
        blocks = [
            json.loads(block)
            for block in re.findall(
                r'<script type="application/ld\+json">(.*?)</script>',
                response.content.decode(),
                re.S,
            )
        ]
        self.assertEqual(
            [block["@type"] for block in blocks],
            ["Organization", "WebApplication", "BreadcrumbList"],
        )
        for rate in mvp_cost.RATES["rates"]:
            self.assertContains(response, f'data-out="first-{rate["id"]}"')

    def test_calculator_is_discoverable(self):
        url = reverse("mvp-cost")
        for page in (
            reverse("services"),
            reverse("research"),
            reverse("blog-list"),
            reverse("blog-detail", args=["mvp-scope-example"]),
            reverse("blog-detail", args=["how-long-does-it-take-to-build-an-mvp"]),
            reverse("sitemap"),
        ):
            self.assertContains(self.client.get(page), url)


class RedirectGeneratorTests(TestCase):
    script = settings.BASE_DIR / "static" / "js" / "redirect-generator.js"

    def run_script(self, code, data=None):
        return json.loads(
            subprocess.run(
                [
                    "node",
                    "-e",
                    "const g = require(process.argv[1]);"
                    "const data = JSON.parse(process.argv[2]);"
                    "const list = (text) => g.readList(text).items;"
                    "const rows = (a, b) => g.match(list(a), list(b));"
                    f"console.log(JSON.stringify({code}));",
                    str(self.script),
                    json.dumps(data),
                ],
                check=True,
                capture_output=True,
                text=True,
            ).stdout
        )

    @unittest.skipUnless(shutil.which("node"), "Node.js is not installed")
    def test_example_table_matches_the_script(self):
        example = views.RedirectGeneratorView.extra_context["example"]
        found = self.run_script(
            "rows(data.old.join('\\n'), data.new.join('\\n')).map(r => "
            "({old: r.from.path + r.from.query, "
            "new: r.to ? r.to.path : '', why: r.why}))",
            example,
        )
        self.assertEqual(
            found,
            [{k: row[k] for k in ("old", "new", "why")} for row in example["rows"]],
        )

    @unittest.skipUnless(shutil.which("node"), "Node.js is not installed")
    def test_rules_for_each_format(self):
        rules = self.run_script(
            "Object.fromEntries(Object.keys(g.FORMATS).map(f => "
            "[f, g.build(rows('/a.html', '/a'), f).text]))"
        )
        self.assertEqual(
            rules,
            {
                "apache": "RewriteEngine On\n"
                "RewriteCond %{ENV:REDIRECT_STATUS} ^$\n"
                "RewriteRule ^/?a\\.html/?$ /a [R=301,L,NE,NS]\n",
                "nginx": 'if ($request_uri ~ "^/a\\.html/?(?:\\?|$)") '
                '{ return 301 "/a$is_args$args"; }\n',
                "files": "/a.html /a 301\n/a.html/ /a 301\n",
                "wordpress": "/a.html,/a,0,301\n",
                "squarespace": "/a.html -> /a 301\n",
                "shopify": "Redirect from,Redirect to\n/a.html,/a\n",
            },
        )

    @unittest.skipUnless(shutil.which("node"), "Node.js is not installed")
    def test_risky_addresses_are_left_out(self):
        reasons = self.run_script(
            "['apache', 'files', 'wordpress', 'squarespace'].map(f => "
            "g.build(rows('/index.html/\\n/b?x=1\\n/gone\\n/About', '/\\n/about'), f)"
            ".left.map(l => l.reason))"
        )
        self.assertEqual(
            reasons,
            [
                ["query", "none"],
                ["index", "query", "none"],
                ["query", "none", "capitals"],
                ["query", "none"],
            ],
        )

    @unittest.skipUnless(shutil.which("node"), "Node.js is not installed")
    def test_reads_messy_lists(self):
        found = self.run_script(
            "g.readList(data, true)",
            "<urlset><url><loc>/a</loc></url></urlset>\n"
            "/b\t200\n/a/\nbad\n/#/app\nhttps://$x/y",
        )
        self.assertEqual([item["path"] for item in found["items"]], ["/a", "/b"])
        self.assertEqual(found["bad"], ["bad", "/#/app", "https://$x/y"])
        self.assertEqual((found["repeats"], found["columns"]), (1, 1))

    @unittest.skipUnless(shutil.which("node"), "Node.js is not installed")
    def test_a_backslash_cannot_end_a_quoted_rule(self):
        rule = self.run_script(
            "g.build([{from: g.parse('/a'), to: g.parse('/b?x=\\\\'), why: 'edited'}],"
            " 'nginx').text"
        )
        self.assertIn('return 301 "/b?x=%5C";', rule)

    @unittest.skipUnless(shutil.which("node"), "Node.js is not installed")
    def test_prefers_the_same_domain(self):
        found = self.run_script(
            "rows('https://e.test/a.html\\nhttps://e.test/b',"
            " 'https://shop.e.test/b\\nhttps://e.test/b\\nhttps://e.test/a')"
            ".map(r => [r.to.host, r.why])"
        )
        self.assertEqual(found, [["e.test", "spelling"], ["e.test", "same"]])

    @unittest.skipUnless(shutil.which("node"), "Node.js is not installed")
    def test_loops_and_chains_are_found(self):
        found = self.run_script(
            "(() => { const r = rows('/x\\n/y', '/n');"
            "r[0].to = g.parse('/y'); r[0].why = 'edited';"
            "r[1].to = g.parse('/y/'); r[1].why = 'edited';"
            "return [[...g.check(r).values()], g.build(r, 'nginx').count]; })()"
        )
        self.assertEqual(found, [["chain", "loop"], 0])

    @unittest.skipUnless(shutil.which("node"), "Node.js is not installed")
    def test_a_new_domain_redirects_unchanged_pages(self):
        self.assertEqual(
            self.run_script(
                "g.build(rows('https://old.test/a', 'https://new.test/a'), "
                "'shopify').text"
            ),
            "Redirect from,Redirect to\n/a,https://new.test/a\n",
        )

    @override_settings(SITE_URL="https://lvtd.test")
    def test_page_has_valid_data(self):
        response = self.client.get(reverse("redirect-generator"))
        self.assertContains(
            response,
            '<link rel="canonical" href="https://lvtd.test/redirect-generator/" />',
        )
        blocks = [
            json.loads(block)
            for block in re.findall(
                r'<script type="application/ld\+json">(.*?)</script>',
                response.content.decode(),
                re.S,
            )
        ]
        self.assertEqual(
            [block["@type"] for block in blocks],
            ["Organization", "WebApplication", "BreadcrumbList"],
        )

    def test_tool_is_discoverable(self):
        url = reverse("redirect-generator")
        for page in (
            reverse("services"),
            reverse("research"),
            reverse("blog-list"),
            reverse("blog-detail", args=["seo-audit-example"]),
            reverse("sitemap"),
        ):
            self.assertContains(self.client.get(page), url)
