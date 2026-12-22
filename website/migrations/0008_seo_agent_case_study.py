from datetime import UTC, datetime

from django.db import migrations

SLUG = "seo-ai-agent-case-study"
DEFAULTS = {
    "title": "SEO AI agent case study: 496 pull requests",
    "summary": (
        "Our SEO agent merged 496 changes on nine websites in 101 days. "
        "See what it shipped, what broke, and every pull request behind the count."
    ),
    "body": (
        "This article is maintained in the repository at "
        "website/templates/website/articles/seo_ai_agent_case_study.html."
    ),
    "published_at": datetime(2026, 12, 22, 20, 0, tzinfo=UTC),
    "is_published": True,
}


def publish(apps, schema_editor):
    posts = apps.get_model("website", "BlogPost").objects.using(
        schema_editor.connection.alias
    )
    posts.get_or_create(slug=SLUG, defaults=DEFAULTS)


def unpublish(apps, schema_editor):
    # Preserve any editorial changes made after publication.
    posts = apps.get_model("website", "BlogPost").objects.using(
        schema_editor.connection.alias
    )
    posts.filter(slug=SLUG, **DEFAULTS).delete()


class Migration(migrations.Migration):
    dependencies = [("website", "0007_studio_introduction")]
    operations = [migrations.RunPython(publish, unpublish)]
