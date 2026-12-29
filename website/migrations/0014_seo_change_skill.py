from datetime import UTC, datetime

from django.db import migrations

CASE_STUDY = "seo-ai-agent-case-study"
EXAMPLES = "ai-automation-examples"
UPDATED_AT = datetime(2026, 12, 29, 12, 45, tzinfo=UTC)
OLD = (
    "Our SEO agent merged 496 changes on nine websites in 101 days. "
    "See what it shipped, what broke, and every pull request behind the count."
)
NEW = (
    "Our SEO agent merged 496 pull requests on nine websites in 101 days. "
    "See what it shipped, what broke, the tools it takes, and a skill file to try."
)


def blog_posts(apps, schema_editor):
    return apps.get_model("website", "BlogPost").objects.using(
        schema_editor.connection.alias
    )


def forwards(apps, schema_editor):
    posts = blog_posts(apps, schema_editor)
    # Leave the summary alone if someone has edited it since publication.
    posts.filter(slug=CASE_STUDY, summary=OLD).update(summary=NEW)
    # Both articles changed in this release: one gained the skill, one links to it.
    posts.filter(slug__in=[CASE_STUDY, EXAMPLES]).update(updated_at=UPDATED_AT)


def backwards(apps, schema_editor):
    blog_posts(apps, schema_editor).filter(slug=CASE_STUDY, summary=NEW).update(
        summary=OLD
    )


class Migration(migrations.Migration):
    dependencies = [("website", "0013_ai_automation_examples")]
    operations = [migrations.RunPython(forwards, backwards)]
