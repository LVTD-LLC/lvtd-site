from datetime import UTC, datetime

from django.db import migrations

SLUG = "how-long-does-it-take-to-build-an-mvp"
DEFAULTS = {
    "title": "How long does it take to build an MVP? Six real timelines",
    "summary": (
        "We checked the public history of six products we built. The first versions "
        "were live within two days. Every one changed in a big way within 60."
    ),
    "body": (
        "This article is maintained in the repository at "
        "website/templates/website/articles/mvp_timelines.html."
    ),
    "published_at": datetime(2026, 12, 22, 23, 10, tzinfo=UTC),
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
    dependencies = [("website", "0008_seo_agent_case_study")]
    operations = [migrations.RunPython(publish, unpublish)]
