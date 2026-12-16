from django.db import migrations

ESTATES = [
    ("Vatican Garden Estate Phase 1 Enugu", "vatican-garden-estate-phase-1-enugu", "Enugu"),
    ("Vatican Garden Estate Phase 1 Asaba", "vatican-garden-estate-phase-1-asaba", "Asaba"),
    ("Vatican Garden Estate Phase 2 Enugu", "vatican-garden-estate-phase-2-enugu", "Enugu"),
    ("Vatican Garden Estate Igbariam", "vatican-garden-estate-igbariam", "Igbariam"),
    ("Canaan City Estate Enugu", "canaan-city-estate-enugu", "Enugu"),
    ("Liberation City Estate Owerri", "liberation-city-estate-owerri", "Owerri"),
]


def seed(apps, schema_editor):
    Estate = apps.get_model("estate", "Estate")
    SitePage = apps.get_model("estate", "SitePage")
    for i, (name, slug, location) in enumerate(ESTATES, start=1):
        Estate.objects.get_or_create(
            slug=slug, defaults={"name": name, "location": location, "order": i}
        )
    SitePage.objects.get_or_create(
        slug="vigor-partnership", defaults={"title": "Vigor Partnership"}
    )


def unseed(apps, schema_editor):
    apps.get_model("estate", "Estate").objects.filter(
        slug__in=[s for _, s, _ in ESTATES], content="", price=""
    ).delete()
    apps.get_model("estate", "SitePage").objects.filter(
        slug="vigor-partnership", content=""
    ).delete()


class Migration(migrations.Migration):
    dependencies = [("estate", "0029_estates_cms")]
    operations = [migrations.RunPython(seed, unseed)]
