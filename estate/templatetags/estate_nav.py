from django import template

from estate.models import Estate

register = template.Library()


@register.simple_tag
def get_nav_estates():
    """Active estates for the public site menu."""
    try:
        return list(Estate.objects.filter(is_active=True, kind="estate").only("name", "slug"))
    except Exception:
        # e.g. migrations not yet applied
        return []


@register.simple_tag
def get_nav_buildings():
    """Active buildings for sale for the public site menu."""
    try:
        return list(Estate.objects.filter(is_active=True, kind="building").only("name", "slug"))
    except Exception:
        return []


@register.simple_tag
def get_estates():
    """Active estates with everything a card needs."""
    try:
        return list(Estate.objects.filter(is_active=True, kind="estate"))
    except Exception:
        return []


@register.simple_tag
def get_buildings():
    """Active buildings for sale with everything a card needs."""
    try:
        return list(Estate.objects.filter(is_active=True, kind="building"))
    except Exception:
        return []


@register.simple_tag
def hero_image(key):
    """URL of the hero image for a page: the admin upload if there is one, else the built-in default."""
    from estate.heroes import DEFAULTS
    try:
        from estate.models import PageHero
        hero = PageHero.objects.filter(key=key).exclude(image="").exclude(image__isnull=True).first()
        if hero and hero.image:
            return hero.image.url
    except Exception:
        pass
    return DEFAULTS.get(key, "")


@register.simple_tag
def get_testimonials():
    """Active client testimonials for 'What Our Clients Say'."""
    try:
        from estate.models import Testimonial
        return list(Testimonial.objects.filter(is_active=True))
    except Exception:
        return []


@register.simple_tag
def get_offices(include_head=True):
    """Active office locations for About and Contact pages."""
    try:
        from estate.models import OfficeLocation
        qs = OfficeLocation.objects.filter(is_active=True)
        if not include_head:
            qs = qs.filter(is_head_office=False)
        return list(qs)
    except Exception:
        return []


@register.simple_tag
def get_site_settings():
    """Site-wide contact details with safe fallback defaults."""
    from types import SimpleNamespace
    try:
        from estate.models import SiteSettings
        return SiteSettings.get_solo()
    except Exception:
        return SimpleNamespace(
            locations_text='Enugu · Owerri · Anambra · Asaba · Lagos',
            head_office_address='23 Liberty Estate Phase 2, by Library Bus Stop, Independence Layout, Enugu',
            primary_phone='+234 708 360 0327',
            secondary_phone='+234 809 164 7093',
            whatsapp_number='2348091647093',
            email='info@vaticanprojects.com',
            inspection_hours='Monday – Saturday · 09:00 – 17:00 WAT',
        )
