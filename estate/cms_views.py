"""Views for the editable estates and site pages (CMS).

Kept in its own module so the large views.py stays untouched.
"""
import os
import re
import uuid

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.files.storage import default_storage
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from .helper import admin_required
from .heroes import HERO_SLOTS, VALID_KEYS, DEFAULTS
from .models import Estate, EstateMedia, SitePage, PageHero


# ---------------------------------------------------------------- helpers

_SCRIPT_RE = re.compile(r'<\s*(script|style|iframe\s+[^>]*srcdoc)[^>]*>.*?<\s*/\s*\1\s*>', re.I | re.S)
_ON_ATTR_RE = re.compile(r'\son\w+\s*=\s*("[^"]*"|\'[^\']*\'|[^\s>]+)', re.I)
_JS_URL_RE = re.compile(r'(href|src)\s*=\s*(["\'])\s*javascript:[^"\']*\2', re.I)


def clean_html(html):
    """Light safety net for editor output: strip scripts, inline handlers, javascript: URLs.

    Only admins can write this content; this guards against accidental pasted junk.
    """
    html = html or ''
    html = _SCRIPT_RE.sub('', html)
    html = _ON_ATTR_RE.sub('', html)
    html = _JS_URL_RE.sub(r'\1=\2#\2', html)
    return html


# ---------------------------------------------------------------- public

def estates_public(request):
    estates = Estate.objects.filter(is_active=True)
    return render(request, "estate/estates.html", {"estates": estates})


def estate_detail(request, slug):
    estate = get_object_or_404(Estate, slug=slug, is_active=True)
    return render(request, "estate/estate_detail.html", {
        "estate": estate,
        "pictures": estate.media.filter(kind="image"),
        "flyers": estate.media.filter(kind="flyer"),
        "other_estates": Estate.objects.filter(is_active=True).exclude(pk=estate.pk),
    })


def site_page(request, slug):
    page = get_object_or_404(SitePage, slug=slug, is_active=True)
    template = "estate/vigor.html" if page.slug == "vigor-partnership" else "estate/site_page.html"
    return render(request, template, {"page": page})


# Pre-filled write-up for a NEW estate: the admin types over it and deletes what does not apply.
ESTATE_STARTER = """<h2>Describe this estate in one headline</h2>
<p>Write a short introduction here: where the estate is, who it is for, and what makes it a good investment.</p>
<h3>Why buy here</h3>
<ul>
<li>First key feature (for example: gated entrance with security)</li>
<li>Second key feature (for example: tarred roads and drainage)</li>
<li>Third key feature</li>
<li>Fourth key feature</li>
</ul>
<h3>Available plots</h3>
<table>
<tr><th>Plot size</th><th>Price</th><th>Payment plan</th></tr>
<tr><td>Example: 300 sqm</td><td>Example: price</td><td>Example: 6 months</td></tr>
<tr><td>Example: 450 sqm</td><td>Example: price</td><td>Example: 9 months</td></tr>
</table>
<h3>Documents</h3>
<ol>
<li>First document (for example: deed of assignment)</li>
<li>Second document (for example: survey plan)</li>
</ol>
<p>Delete any section you do not need. Use the toolbar to add pictures, links or more headings.</p>"""


# ---------------------------------------------------------------- dashboard: estates

@login_required
@admin_required
def estates_manage(request):
    return render(request, "user/estates_manage.html", {
        "estates": Estate.objects.all(),
        "pages": SitePage.objects.all(),
    })


MAX_ROWS = 30


def _clean_list(values, max_len=200):
    """Trim, drop blanks, cap the number and length of rows."""
    out = []
    for v in values:
        v = (v or "").strip()[:max_len]
        if v:
            out.append(v)
        if len(out) >= MAX_ROWS:
            break
    return out


def _clean_plots(sizes, prices, plans):
    rows = []
    for a, b, c in zip(sizes, prices, plans):
        row = {"size": (a or "").strip()[:80], "price": (b or "").strip()[:80], "plan": (c or "").strip()[:80]}
        if row["size"] or row["price"] or row["plan"]:
            rows.append(row)
        if len(rows) >= MAX_ROWS:
            break
    return rows


def _save_estate_from_post(request, estate):
    p = request.POST
    estate.name = p.get("name", "").strip()
    estate.location = p.get("location", "").strip()
    estate.summary = p.get("summary", "").strip()
    estate.price = p.get("price", "").strip()
    estate.video_url = p.get("video_url", "").strip()
    estate.content = clean_html(p.get("content", ""))
    estate.layout_mode = p.get("layout_mode") if p.get("layout_mode") in ("free", "guided") else "free"
    estate.headline = p.get("headline", "").strip()[:200]
    estate.intro = p.get("intro", "").strip()[:3000]
    estate.features = _clean_list(p.getlist("features"))
    estate.documents = _clean_list(p.getlist("documents"))
    estate.points = _clean_list(p.getlist("points"), 120)
    estate.plots = _clean_plots(p.getlist("plot_size"), p.getlist("plot_price"), p.getlist("plot_plan"))
    estate.is_active = "is_active" in p
    try:
        estate.order = int(p.get("order") or 0)
    except ValueError:
        estate.order = 0
    if request.FILES.get("cover_image"):
        estate.cover_image = request.FILES["cover_image"]
    if p.get("remove_cover") and not request.FILES.get("cover_image"):
        estate.cover_image = None
    if request.FILES.get("video_file"):
        estate.video_file = request.FILES["video_file"]
    if p.get("remove_video_file") and not request.FILES.get("video_file"):
        estate.video_file = None
    estate.save()

    # new pictures / flyers
    for kind, field in (("image", "pictures"), ("flyer", "flyers")):
        for f in request.FILES.getlist(field):
            EstateMedia.objects.create(estate=estate, kind=kind, file=f)


@login_required
@admin_required
def estate_create(request):
    if request.method == "POST":
        if not request.POST.get("name", "").strip():
            messages.error(request, "Estate name is required.")
            return render(request, "user/estate_form.html", {
                "estate": None,
                "starter_content": request.POST.get("content", ""),
            })
        estate = Estate()
        _save_estate_from_post(request, estate)
        messages.success(request, f"'{estate.name}' created.")
        return redirect("estate_edit", estate_id=estate.id)
    return render(request, "user/estate_form.html", {"estate": None, "starter_content": ESTATE_STARTER})


@login_required
@admin_required
def estate_edit(request, estate_id):
    estate = get_object_or_404(Estate, id=estate_id)
    if request.method == "POST":
        if not request.POST.get("name", "").strip():
            messages.error(request, "Estate name is required.")
        else:
            _save_estate_from_post(request, estate)
            messages.success(request, f"'{estate.name}' saved.")
        return redirect("estate_edit", estate_id=estate.id)
    return render(request, "user/estate_form.html", {"estate": estate})


@login_required
@admin_required
@require_POST
def estate_delete(request, estate_id):
    estate = get_object_or_404(Estate, id=estate_id)
    name = estate.name
    estate.delete()
    messages.success(request, f"'{name}' deleted.")
    return redirect("estates_manage")


@login_required
@admin_required
@require_POST
def estate_toggle(request, estate_id):
    estate = get_object_or_404(Estate, id=estate_id)
    estate.is_active = not estate.is_active
    estate.save(update_fields=["is_active", "updated_at"])
    return redirect("estates_manage")


@login_required
@admin_required
@require_POST
def estate_media_delete(request, media_id):
    media = get_object_or_404(EstateMedia, id=media_id)
    estate_id = media.estate_id
    media.delete()
    messages.success(request, "File removed.")
    return redirect("estate_edit", estate_id=estate_id)


# ---------------------------------------------------------------- dashboard: pages

@login_required
@admin_required
def page_edit(request, slug):
    page = get_object_or_404(SitePage, slug=slug)
    if request.method == "POST":
        page.title = request.POST.get("title", "").strip() or page.title
        page.content = clean_html(request.POST.get("content", ""))
        page.is_active = "is_active" in request.POST
        page.video_title = request.POST.get("video_title", "").strip()[:150]
        page.video_description = request.POST.get("video_description", "").strip()[:300]
        vf = request.FILES.get("video_file")
        if vf:
            if os.path.splitext(vf.name)[1].lower() not in {".mp4", ".webm", ".mov", ".m4v"}:
                messages.error(request, "Video must be an mp4, webm or mov file. Nothing was saved.")
                return redirect("page_edit", slug=page.slug)
            if vf.size > 150 * 1024 * 1024:
                messages.error(request, "Video must be under 150MB. Nothing was saved.")
                return redirect("page_edit", slug=page.slug)
            page.video_file = vf
        elif request.POST.get("remove_video_file"):
            page.video_file = None
        page.save()
        messages.success(request, f"'{page.title}' saved.")
        return redirect("page_edit", slug=page.slug)
    return render(request, "user/page_form.html", {"page": page})


# ---------------------------------------------------------------- editor image upload

_ALLOWED_IMG = {".jpg", ".jpeg", ".png", ".gif", ".webp"}


@login_required
@admin_required
@require_POST
def editor_upload(request):
    """Receives an image from the rich text editor and returns its URL."""
    f = request.FILES.get("file")
    if not f:
        return JsonResponse({"error": "No file"}, status=400)
    ext = os.path.splitext(f.name)[1].lower()
    if ext not in _ALLOWED_IMG:
        return JsonResponse({"error": "Only jpg, png, gif or webp images are allowed."}, status=400)
    if f.size > 10 * 1024 * 1024:
        return JsonResponse({"error": "Image must be under 10MB."}, status=400)
    name = default_storage.save(f"editor/{uuid.uuid4().hex}{ext}", f)
    return JsonResponse({"url": default_storage.url(name)})


# ---------------------------------------------------------------- dashboard: hero images

def _optimise_hero(upload):
    """Shrink very large photos so pages stay fast; returns a ContentFile (JPEG)."""
    from io import BytesIO
    from django.core.files.base import ContentFile
    from PIL import Image
    img = Image.open(upload)
    img = img.convert("RGB")
    img.thumbnail((2400, 2400))
    buf = BytesIO()
    img.save(buf, "JPEG", quality=85, optimize=True, progressive=True)
    return ContentFile(buf.getvalue())


@login_required
@admin_required
def hero_images(request):
    existing = {h.key: h for h in PageHero.objects.all()}
    slots = []
    for key, label, where, default in HERO_SLOTS:
        h = existing.get(key)
        has_custom = bool(h and h.image)
        slots.append({
            "key": key, "label": label, "where": where,
            "custom": has_custom,
            "url": h.image.url if has_custom else default,
        })
    return render(request, "user/hero_images.html", {"slots": slots})


@login_required
@admin_required
@require_POST
def hero_image_save(request, key):
    if key not in VALID_KEYS:
        messages.error(request, "Unknown page.")
        return redirect("hero_images")
    hero, _ = PageHero.objects.get_or_create(key=key)
    if request.POST.get("reset"):
        if hero.image:
            hero.image.delete(save=False)
        hero.image = None
        hero.save()
        messages.success(request, "Hero image reset to the default.")
        return redirect("hero_images")
    f = request.FILES.get("image")
    if not f:
        messages.error(request, "Please choose an image first.")
        return redirect("hero_images")
    ext = os.path.splitext(f.name)[1].lower()
    if ext not in _ALLOWED_IMG:
        messages.error(request, "Only jpg, png or webp images are allowed.")
        return redirect("hero_images")
    try:
        data = _optimise_hero(f)
    except Exception:
        messages.error(request, "That file could not be read as an image.")
        return redirect("hero_images")
    if hero.image:
        hero.image.delete(save=False)
    hero.image.save(f"{key}-{uuid.uuid4().hex[:8]}.jpg", data, save=True)
    messages.success(request, "Hero image updated.")
    return redirect("hero_images")
