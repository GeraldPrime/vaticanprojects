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
