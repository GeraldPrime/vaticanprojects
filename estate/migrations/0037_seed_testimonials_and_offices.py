from django.db import migrations


def seed_content(apps, schema_editor):
    SiteSettings = apps.get_model('estate', 'SiteSettings')
    OfficeLocation = apps.get_model('estate', 'OfficeLocation')
    Testimonial = apps.get_model('estate', 'Testimonial')

    SiteSettings.objects.get_or_create(
        pk=1,
        defaults={
            'locations_text': 'Enugu · Owerri · Anambra · Asaba · Lagos',
            'head_office_address': '23 Liberty Estate Phase 2, by Library Bus Stop, Independence Layout, Enugu',
            'primary_phone': '+234 708 360 0327',
            'secondary_phone': '+234 809 164 7093',
            'whatsapp_number': '2348091647093',
            'email': 'info@vaticanprojects.com',
            'inspection_hours': 'Monday – Saturday · 09:00 – 17:00 WAT',
        },
    )

    if not OfficeLocation.objects.exists():
        offices = [
            ('Enugu · Head Office', 'Head Office', '23 Liberty Estate Phase 2, By Library Bustop, Independence Layout, Enugu.', '07083600327', True, 1),
            ('Lagos', 'Branch Office', 'Suite 311, 2nd Floor, Destiny Plaza, Beside Market Square, by Man City Bustop, Ago Palace-way Okota, Lagos.', '09084823980', False, 2),
            ('Asaba', 'Branch Office', 'Suite 26, De-Park Plaza, 135 Ibusa Road, Off Coker Bustop, Asaba, Delta State.', '07017827131', False, 3),
            ('Awka', 'Branch Office', 'Hall Mart Plaza, By Udoka Bustop, By Kwata Bridge, Awka, Anambra State.', '08135570158', False, 4),
            ('Owerri', 'Branch Office', 'Plot CR/27 House Area V, By Holy Rosary Bustop, New Owerri, Port Harcourt Expressway, Owerri, Imo State.', '07039146609', False, 5),
        ]
        for name, label, address, phone, is_hq, order in offices:
            OfficeLocation.objects.create(
                name=name,
                label=label,
                address=address,
                phone=phone,
                is_head_office=is_hq,
                is_active=True,
                order=order,
            )

    if not Testimonial.objects.exists():
        quotes = [
            "Finding a home was stress-free with them! The process was smooth, and I got a great deal. Highly recommend their services!",
            "Their estates are well-planned, with good roads and constant power. I'm really happy with my investment!",
            "From my first inquiry to moving in, their team was professional and supportive. The security and drainage systems are top-notch!",
            "I love the estate's clean environment, reliable water supply, and spacious layout. It's the best real estate decision I've made!",
        ]
        for idx, quote in enumerate(quotes, start=1):
            Testimonial.objects.create(
                quote=quote,
                author='Verified Client',
                role='',
                is_active=True,
                order=idx,
            )


def unseed_content(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('estate', '0036_officelocation_sitesettings_testimonial'),
    ]

    operations = [
        migrations.RunPython(seed_content, unseed_content),
    ]
