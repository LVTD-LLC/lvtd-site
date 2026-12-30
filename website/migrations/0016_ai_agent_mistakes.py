from datetime import UTC, datetime

from django.db import migrations

SLUG = "ai-agent-mistakes"
EXAMPLES = "ai-automation-examples"
DEFAULTS = {
    "title": "AI agent mistakes: 50 real examples from our own work",
    "summary": (
        "Our AI agents shipped these mistakes, and all had passed automated checks. "
        "See what went wrong, how long each lasted, and what to ask."
    ),
    "body": (
        "This article is maintained in the repository at "
        "website/templates/website/articles/ai_agent_mistakes.html."
    ),
    "published_at": datetime(2026, 12, 30, 16, 45, tzinfo=UTC),
    "is_published": True,
}


def publish(apps, schema_editor):
    posts = apps.get_model("website", "BlogPost").objects.using(
        schema_editor.connection.alias
    )
    posts.get_or_create(slug=SLUG, defaults=DEFAULTS)


def touch_examples(apps, schema_editor):
    # The AI automation examples gained a link to this article in the same release.
    posts = apps.get_model("website", "BlogPost").objects.using(
        schema_editor.connection.alias
    )
    posts.filter(slug=EXAMPLES).update(updated_at=DEFAULTS["published_at"])


def unpublish(apps, schema_editor):
    # Preserve any editorial changes made after publication.
    posts = apps.get_model("website", "BlogPost").objects.using(
        schema_editor.connection.alias
    )
    posts.filter(slug=SLUG, **DEFAULTS).delete()


class Migration(migrations.Migration):
    dependencies = [("website", "0015_agent_cost_calculator_link")]
    operations = [
        migrations.RunPython(publish, unpublish),
        migrations.RunPython(touch_examples, migrations.RunPython.noop),
    ]
