from datetime import UTC, datetime

from django.db import migrations

UPDATED_AT = datetime(2026, 12, 30, 12, 30, tzinfo=UTC)


def forwards(apps, schema_editor):
    # The article now links to the AI agent cost calculator.
    apps.get_model("website", "BlogPost").objects.using(
        schema_editor.connection.alias
    ).filter(slug="ai-automation-examples").update(updated_at=UPDATED_AT)


class Migration(migrations.Migration):
    dependencies = [("website", "0014_seo_change_skill")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
