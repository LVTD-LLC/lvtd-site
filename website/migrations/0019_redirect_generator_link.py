from datetime import UTC, datetime

from django.db import migrations

UPDATED_AT = datetime(2027, 1, 2, 12, 30, tzinfo=UTC)


def forwards(apps, schema_editor):
    # The SEO audit example now links to the redirect generator.
    apps.get_model("website", "BlogPost").objects.using(
        schema_editor.connection.alias
    ).filter(slug="seo-audit-example").update(updated_at=UPDATED_AT)


class Migration(migrations.Migration):
    dependencies = [("website", "0018_mvp_cost_calculator_links")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
