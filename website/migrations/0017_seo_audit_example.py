from datetime import UTC, datetime

from django.db import migrations

SLUG = "seo-audit-example"
LINKING_ARTICLES = ["aeo-audit-example", "seo-ai-agent-case-study"]
DEFAULTS = {
    "title": "SEO audit example: 18 real problems and how we fixed them",
    "summary": (
        "A sample SEO audit report with 18 problems from eight of our own websites, "
        "in the order to fix them, and a spreadsheet you can copy."
    ),
    "body": (
        "This article is maintained in the repository at "
        "website/templates/website/articles/seo_audit_example.html."
    ),
    "published_at": datetime(2026, 12, 31, 12, 30, tzinfo=UTC),
    "is_published": True,
}


def publish(apps, schema_editor):
    posts = apps.get_model("website", "BlogPost").objects.using(
        schema_editor.connection.alias
    )
    posts.get_or_create(slug=SLUG, defaults=DEFAULTS)


def touch_linking_articles(apps, schema_editor):
    # Both articles gained a link to this one in the same release.
    posts = apps.get_model("website", "BlogPost").objects.using(
        schema_editor.connection.alias
    )
    posts.filter(slug__in=LINKING_ARTICLES).update(updated_at=DEFAULTS["published_at"])


def unpublish(apps, schema_editor):
    # Preserve any editorial changes made after publication.
    posts = apps.get_model("website", "BlogPost").objects.using(
        schema_editor.connection.alias
    )
    posts.filter(slug=SLUG, **DEFAULTS).delete()


class Migration(migrations.Migration):
    dependencies = [("website", "0016_ai_agent_mistakes")]
    operations = [
        migrations.RunPython(publish, unpublish),
        migrations.RunPython(touch_linking_articles, migrations.RunPython.noop),
    ]
