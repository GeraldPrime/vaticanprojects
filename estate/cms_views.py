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
from .models import Estate, EstateMedia, SitePage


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


# ---------------------------------------------------------------- dashboard: estates

@login_required
@admin_required
def estates_manage(request):
    return render(request, "user/estates_manage.html", {
        "estates": Estate.objects.all(),
        "pages": SitePage.objects.all(),
    })


def _save_estate_from_post(request, estate):
    p = request.POST
    estate.name = p.get("name", "").strip()
    estate.location = p.get("location", "").strip()
    estate.summary = p.get("summary", "").strip()
    estate.price = p.get("price", "").strip()
    estate.video_url = p.get("video_url", "").strip()
    estate.content = clean_html(p.get("content", ""))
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
            return render(request, "user/estate_form.html", {"estate": None})
        estate = Estate()
        _save_estate_from_post(request, estate)
        messages.success(request, f"'{estate.name}' created.")
        return redirect("estate_edit", estate_id=estate.id)
    return render(request, "user/estate_form.html", {"estate": None})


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
