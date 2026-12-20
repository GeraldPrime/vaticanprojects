from django import template

from estate.models import Estate

register = template.Library()


@register.simple_tag
def get_nav_estates():
    """Active estates for the public site menu."""
    try:
        return list(Estate.objects.filter(is_active=True).only("name", "slug"))
    except Exception:
        # e.g. migrations not yet applied
        return []


@register.simple_tag
def get_estates():
    """Active estates with everything a card needs."""
    try:
        return list(Estate.objects.filter(is_active=True))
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
