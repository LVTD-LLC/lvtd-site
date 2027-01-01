from datetime import UTC, datetime

from django.db import migrations

UPDATED_AT = datetime(2027, 1, 1, 12, 30, tzinfo=UTC)
LINKING_ARTICLES = ["mvp-scope-example", "how-long-does-it-take-to-build-an-mvp"]


def forwards(apps, schema_editor):
    # Both articles now link to the MVP cost calculator.
    apps.get_model("website", "BlogPost").objects.using(
        schema_editor.connection.alias
    ).filter(slug__in=LINKING_ARTICLES).update(updated_at=UPDATED_AT)


class Migration(migrations.Migration):
    dependencies = [("website", "0017_seo_audit_example")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
