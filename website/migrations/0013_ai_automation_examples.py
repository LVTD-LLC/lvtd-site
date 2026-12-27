from datetime import UTC, datetime

from django.db import migrations

SLUG = "ai-automation-examples"
CASE_STUDY = "seo-ai-agent-case-study"
DEFAULTS = {
    "title": "AI automation examples: four jobs our agents do",
    "summary": (
        "A jobs board, a newsletter, code review, and website updates: what starts "
        "each job, what the agent does alone, and what went wrong."
    ),
    "body": (
        "This article is maintained in the repository at "
        "website/templates/website/articles/ai_automation_examples.html."
    ),
    "published_at": datetime(2026, 12, 27, 12, 25, tzinfo=UTC),
    "is_published": True,
}


def publish(apps, schema_editor):
    posts = apps.get_model("website", "BlogPost").objects.using(
        schema_editor.connection.alias
    )
    posts.get_or_create(slug=SLUG, defaults=DEFAULTS)


def touch_case_study(apps, schema_editor):
    # The case study gained a link to this article in the same release.
    posts = apps.get_model("website", "BlogPost").objects.using(
        schema_editor.connection.alias
    )
    posts.filter(slug=CASE_STUDY).update(updated_at=DEFAULTS["published_at"])


def unpublish(apps, schema_editor):
    # Preserve any editorial changes made after publication.
    posts = apps.get_model("website", "BlogPost").objects.using(
        schema_editor.connection.alias
    )
    posts.filter(slug=SLUG, **DEFAULTS).delete()


class Migration(migrations.Migration):
    dependencies = [("website", "0012_mvp_scope_example")]
    operations = [
        migrations.RunPython(publish, unpublish),
        migrations.RunPython(touch_case_study, migrations.RunPython.noop),
    ]
