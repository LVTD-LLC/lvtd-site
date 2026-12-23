from datetime import UTC, datetime

from django.db import migrations

SLUG = "aeo-audit-example"
DEFAULTS = {
    "title": "AEO audit example: what we found on our own site",
    "summary": (
        "We checked the 33 pages in lvtd.dev's sitemap for AI search. See the nine "
        "problems we found, what we fixed, and a report you can copy."
    ),
    "body": (
        "This article is maintained in the repository at "
        "website/templates/website/articles/aeo_audit_example.html."
    ),
    "published_at": datetime(2026, 12, 23, 12, 40, tzinfo=UTC),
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
    dependencies = [("website", "0010_mvp_article_summary")]
    operations = [migrations.RunPython(publish, unpublish)]
