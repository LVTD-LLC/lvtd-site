from django.urls import path
from django.views.generic import RedirectView

from website import games, indexnow_views, views

urlpatterns = [
    path("robots.txt", views.robots_txt, name="robots"),
    path("sitemap.xml", views.sitemap_xml, name="sitemap"),
    path("indexnow-key.txt", indexnow_views.ownership_key, name="indexnow-key"),
    path(
        "deployment.txt",
        indexnow_views.deployment_revision,
        name="deployment-revision",
    ),
    path("", views.HomePageView.as_view(), name="home"),
    path("favicon.ico", views.favicon, name="favicon"),
    path("media-kit/", views.MediaKitView.as_view(), name="media-kit"),
    path("products/", views.ProductsView.as_view(), name="products"),
    path("services/", views.ServicesView.as_view(), name="services"),
    path("games/", games.games_index, name="games"),
    path(
        "projects/",
        RedirectView.as_view(
            pattern_name="products", permanent=True, query_string=True
        ),
    ),
    path(
        "projects/<slug:slug>/",
        views.ProjectDetailView.as_view(),
        name="project-detail",
    ),
    path("research/", views.ResearchView.as_view(), name="research"),
    path("ai-steering", views.AISteeringView.as_view(), name="ai-steering"),
    path(
        "ai-steering/",
        RedirectView.as_view(
            pattern_name="ai-steering", permanent=True, query_string=True
        ),
    ),
    path(
        "ai-agent-cost-calculator/",
        views.AgentCostView.as_view(),
        name="agent-cost",
    ),
    path(
        "mvp-cost-calculator/",
        views.MVPCostView.as_view(),
        name="mvp-cost",
    ),
    path(
        "redirect-generator/",
        views.RedirectGeneratorView.as_view(),
        name="redirect-generator",
    ),
    path("blog/", views.BlogListView.as_view(), name="blog-list"),
    path(
        "blog/diamond-cut-study/",
        views.DiamondStudyView.as_view(),
        name="diamond-study",
    ),
    path("blog/<slug:slug>/", views.BlogDetailView.as_view(), name="blog-detail"),
    path("tos/", views.TermsOfServiceView.as_view(), name="terms-of-service"),
    path("privacy/", views.PrivacyPolicyView.as_view(), name="privacy-policy"),
    path(
        "api/stripe/webhook",
        views.StripeWebhookView.as_view(),
        name="stripe-webhook",
    ),
]
