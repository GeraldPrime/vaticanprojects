"""Registry of editable hero (banner) images: key, label, where it shows, and the built-in default."""

_IMG = "/static/estate/images/anew/"

HERO_SLOTS = [
    ("home", "Home page", "The big banner at the top of the home page", _IMG + "design/monolith.jpg"),
    ("about", "About page", "Banner at the top of About", _IMG + "design/courtyard.jpg"),
    ("estates", "Our Estates page", "Banner above the list of estates", _IMG + "design/masterplan.jpg"),
    ("estate_default", "Estate pages (fallback)", "Used on an estate page that has no cover image of its own", _IMG + "design/masterplan.jpg"),
    ("vigor", "Vigor Partnership page", "Banner at the top of Vigor Partnership", _IMG + "vigor/hero.jpg"),
    ("downloads", "Downloads page", "Banner at the top of Downloads", _IMG + "formpic1.jpg"),
    ("gallery", "Gallery page", "Banner at the top of Gallery", _IMG + "building-with-colorful-walls.jpg"),
    ("realtors_check", "Check Realtor page", "Banner at the top of Check Realtor", _IMG + "manonlaptop.jpg"),
    ("contact", "Contact page", "Banner at the top of Contact Us", _IMG + "womanmakingcallss.jpg"),
    ("home_banner", "Home page: 'Now Selling' banner", "The photo behind 'Now Selling' further down the home page", _IMG + "design/valley.jpg"),
]

DEFAULTS = {k: d for k, _l, _w, d in HERO_SLOTS}
VALID_KEYS = set(DEFAULTS)
