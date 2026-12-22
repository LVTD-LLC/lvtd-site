from django.db import migrations

SLUG = "how-long-does-it-take-to-build-an-mvp"
OLD = (
    "We checked the public history of six products we built. The first versions "
    "were live within two days. Every one changed in a big way within 60."
)
NEW = (
    "We checked the public history of six products we built. The first versions "
    "were ready within two days. Every one changed in a big way within 60."
)


def replace_summary(apps, schema_editor, old, new):
    # Leave the summary alone if someone has edited it since publication.
    posts = apps.get_model("website", "BlogPost").objects.using(
        schema_editor.connection.alias
    )
    posts.filter(slug=SLUG, summary=old).update(summary=new)


def forwards(apps, schema_editor):
    replace_summary(apps, schema_editor, OLD, NEW)


def backwards(apps, schema_editor):
    replace_summary(apps, schema_editor, NEW, OLD)


class Migration(migrations.Migration):
    dependencies = [("website", "0009_mvp_timeline_article")]
    operations = [migrations.RunPython(forwards, backwards)]
