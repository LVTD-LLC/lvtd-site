from datetime import UTC, datetime

from django.db import migrations

SLUG = "mvp-scope-example"
TIMELINES = "how-long-does-it-take-to-build-an-mvp"
DEFAULTS = {
    "title": "MVP scope example: a real document and a template",
    "summary": (
        "The scope we wrote for CiteGuild before we built it, what happened to all "
        "16 items by December, and a one-page template you can copy."
    ),
    "body": (
        "This article is maintained in the repository at "
        "website/templates/website/articles/mvp_scope_example.html."
    ),
    "published_at": datetime(2026, 12, 25, 12, 25, tzinfo=UTC),
    "is_published": True,
}


def publish(apps, schema_editor):
    posts = apps.get_model("website", "BlogPost").objects.using(
        schema_editor.connection.alias
    )
    posts.get_or_create(slug=SLUG, defaults=DEFAULTS)


def touch_timelines(apps, schema_editor):
    # The timelines article gained a link and a correction in this release.
    posts = apps.get_model("website", "BlogPost").objects.using(
        schema_editor.connection.alias
    )
    posts.filter(slug=TIMELINES).update(updated_at=DEFAULTS["published_at"])


def unpublish(apps, schema_editor):
    # Preserve any editorial changes made after publication.
    posts = apps.get_model("website", "BlogPost").objects.using(
        schema_editor.connection.alias
    )
    posts.filter(slug=SLUG, **DEFAULTS).delete()


class Migration(migrations.Migration):
    dependencies = [("website", "0011_aeo_audit_example")]
    operations = [
        migrations.RunPython(publish, unpublish),
        migrations.RunPython(touch_timelines, migrations.RunPython.noop),
    ]
