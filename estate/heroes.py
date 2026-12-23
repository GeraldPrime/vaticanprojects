"""Registry of editable hero (banner) images: key, label, where it shows, and the built-in default."""

_IMG = "/static/estate/images/anew/"
_D = _IMG + "design/"

HERO_SLOTS = [
    ("home", "Home page", "The large picture under the VATICAN title on the home page", _D + "home-1.jpg"),
    ("home_banner", "Home page: investment house picture", "The picture beside 'Your Trusted Investment House'", _D + "investment-house.jpg"),
    ("about", "About page", "The wide picture under the heading on About", _D + "about-1.jpg"),
    ("estates", "Our Estates page", "The wide picture above the list of estates", _D + "estates-1.jpg"),
    ("estate_default", "Estate pages (fallback)", "Used on an estate page that has no cover image of its own", _D + "estates-1.jpg"),
    ("buildings", "Building Projects page", "The wide picture at the top of Building Projects", _D + "build-1.jpg"),
    ("ishiagu", "Ishiagu Market page", "The wide picture at the top of Ishiagu New Market Shops", _D + "ishiagu-1.jpg"),
    ("vigor", "Vigor Partnership page", "Banner at the top of Vigor Partnership", _IMG + "vigor/hero.jpg"),
    ("home_tile_estates", "Home page: Our Estates tile", "Small picture on the 'Our Estates' tile on the home page", _D + "home-2.jpg"),
    ("home_tile_buildings", "Home page: Building Projects tile", "Small picture on the 'Building Projects' tile on the home page", _D + "home-3.jpg"),
    ("home_tile_shops", "Home page: Market Shops tile", "Small picture on the 'Market Shops' tile on the home page", _D + "home-4.jpg"),
    ("ishiagu_card", "Ishiagu card (Home and Estates pages)", "Picture on the Ishiagu New Market Shops card", _D + "home-9.jpg"),
    ("about_side", "About page: side picture", "The picture further down the About page", _D + "home-5.jpg"),
    ("build_1", "Building 1: 3-Bedroom Bungalow (Canaan)", "Card picture on Building Projects", _IMG + "bungalow (1).png"),
    ("build_2", "Building 2: 4-Bedroom Fully Detached Duplex", "Card picture on Building Projects", _IMG + "duplex2.png"),
    ("build_3", "Building 3: 5-Bedroom Duplex", "Card picture on Building Projects", _IMG + "5bedroomduplex.jpg"),
    ("build_4", "Building 4: 4-Bedroom Duplex", "Card picture on Building Projects", _IMG + "4bedroomduplex.jpg"),
    ("build_5", "Building 5: 4-Bedroom Bungalow", "Card picture on Building Projects", _IMG + "4bedroombungalow.jpg"),
    ("build_6", "Building 6: 3-Bedroom Bungalow (Redan)", "Card picture on Building Projects", _IMG + "3bedroombungalow.jpg"),
    ("build_7", "Building 7: 2-Bedroom Semi-Detached Bungalow", "Card picture on Building Projects", _IMG + "2bedroombungalow.jpg"),
    ("ishiagu_photo_1", "Ishiagu page: photo 1", "First shop photo near the bottom of the Ishiagu page", "/static/estate/images/shops/shop2.jpg"),
    ("ishiagu_photo_2", "Ishiagu page: photo 2", "Second shop photo near the bottom of the Ishiagu page", "/static/estate/images/shops/shop3.jpg"),
    ("vigor_developer", "Vigor: Developer-to-Developer", "Picture on the first investment window", _IMG + "vigor/developer.jpg"),
    ("vigor_investor", "Vigor: Grassroots Investment Partnership", "Picture on the second investment window", _IMG + "vigor/investor.jpg"),
    ("vigor_landowner", "Vigor: Landowner Joint Venture", "Picture on the third investment window", _IMG + "vigor/landowner.jpg"),
]

DEFAULTS = {k: d for k, _l, _w, d in HERO_SLOTS}
VALID_KEYS = set(DEFAULTS)
