import os

from django.conf import settings
from django.core.files import File
from django.core.files.storage import default_storage
from django.db import migrations
from django.utils.text import slugify

# The seven buildings that were hard-coded on the old Building Projects page.
BUILDINGS = [
    ("3-Bedroom Bungalow", "Canaan City, Enugu", "3", "132 sqm", "N65M",
     "Fully finished bungalow on a 460m² plot, with installment available.", "bungalow (1).png"),
    ("4-Bedroom Fully Detached Duplex", "Canaan City, Enugu", "4", "229.7 sqm", "N100M",
     "229.7m² duplex with a 14.2m² boys' quarters. Outright price N100M.", "duplex2.png"),
    ("5-Bedroom Duplex", "Redan City, Obinze, Owerri", "5", "277.23 sqm", "N157M",
     "277.23sqm building on a 500sqm plot, with 25.37sqm boys' quarters and an 18sqm gate house.", "5bedroomduplex.jpg"),
    ("4-Bedroom Duplex", "Redan City, Obinze, Owerri", "4", "234.11 sqm", "N132M",
     "234.11sqm duplex with boys' quarters and gate house.", "4bedroomduplex.jpg"),
    ("4-Bedroom Bungalow", "Redan City, Obinze, Owerri", "4", "177.76 sqm", "N85M",
     "177.76sqm bungalow, built for comfortable family living.", "4bedroombungalow.jpg"),
    ("3-Bedroom Bungalow (Redan City)", "Redan City, Obinze, Owerri", "3", "160.88 sqm", "N72M",
     "160.88sqm bungalow with a practical, efficient layout.", "3bedroombungalow.jpg"),
    ("2-Bedroom Semi-Detached Bungalow", "Redan City, Obinze, Owerri", "2", "269.23 sqm", "N50.4M",
     "269.23sqm semi-detached bungalow, an entry point into Redan City.", "2bedroombungalow.jpg"),
]


def seed(apps, schema_editor):
    Estate = apps.get_model("estate", "Estate")
    if Estate.objects.filter(kind="building").exists():
        return
    src_dir = os.path.join(settings.BASE_DIR, "estate", "static", "estate", "images", "anew")
    for order, (name, location, beds, size, price, desc, img) in enumerate(BUILDINGS, start=1):
        base = slugify(name) or "building"
        slug, n = base, 2
        while Estate.objects.filter(slug=slug).exists():
            slug = f"{base}-{n}"
            n += 1
        b = Estate(
            name=name, slug=slug, kind="building", location=location, summary=desc, price=price,
            bedrooms=beds, building_size=size, status="available", layout_mode="guided",
            headline="", intro=desc, order=order, is_active=True,
        )
        path = os.path.join(src_dir, img)
        if os.path.exists(path):
            with open(path, "rb") as fh:
                saved = default_storage.save("estates/covers/" + os.path.basename(img), File(fh))
            b.cover_image = saved
        b.save()


class Migration(migrations.Migration):
    dependencies = [("estate", "0039_estate_kind_building")]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
