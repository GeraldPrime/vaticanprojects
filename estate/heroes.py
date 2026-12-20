"""Registry of editable hero (banner) images: key, label, where it shows, and the built-in default."""

_IMG = "/static/estate/images/anew/"
_D = _IMG + "design/"

HERO_SLOTS = [
    ("home", "Home page", "The large picture under the VATICAN title on the home page", _D + "home-1.jpg"),
    ("home_banner", "Home page: investment house picture", "The picture beside 'Your Trusted Investment House'", _D + "home-5.jpg"),
    ("about", "About page", "The wide picture under the heading on About", _D + "about-1.jpg"),
    ("estates", "Our Estates page", "The wide picture above the list of estates", _D + "estates-1.jpg"),
    ("estate_default", "Estate pages (fallback)", "Used on an estate page that has no cover image of its own", _D + "estates-1.jpg"),
    ("buildings", "Building Projects page", "The wide picture at the top of Building Projects", _D + "build-1.jpg"),
    ("ishiagu", "Ishiagu Market page", "The wide picture at the top of Ishiagu New Market Shops", _D + "ishiagu-1.jpg"),
    ("vigor", "Vigor Partnership page", "Banner at the top of Vigor Partnership", _IMG + "vigor/hero.jpg"),
]

DEFAULTS = {k: d for k, _l, _w, d in HERO_SLOTS}
VALID_KEYS = set(DEFAULTS)
