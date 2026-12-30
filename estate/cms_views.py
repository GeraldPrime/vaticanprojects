"""Views for the editable estates and site pages (CMS).

Kept in its own module so the large views.py stays untouched.
"""
import os
import re
import uuid
from urllib.parse import urlencode

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.files.storage import default_storage
from django.core.mail import send_mail
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.views.decorators.http import require_POST

from .helper import admin_required
from .heroes import HERO_SLOTS, VALID_KEYS, DEFAULTS
from .models import Estate, EstateMedia, SitePage, PageHero, VigorInquiry, VigorPackage, Testimonial, SiteSettings, OfficeLocation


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
    estates = Estate.objects.filter(is_active=True, kind="estate")
    return render(request, "estate/estates.html", {"estates": estates})


def _detail_response(request, estate):
    return render(request, "estate/estate_detail.html", {
        "estate": estate,
        "pictures": estate.media.filter(kind="image"),
        "flyers": estate.media.filter(kind="flyer"),
        "other_estates": Estate.objects.filter(is_active=True, kind=estate.kind).exclude(pk=estate.pk),
    })


def estate_detail(request, slug):
    estate = get_object_or_404(Estate, slug=slug, is_active=True)
    if estate.is_building:
        return redirect("building_detail", slug=estate.slug)
    return _detail_response(request, estate)


def buildings_for_sale(request):
    info_page = SitePage.objects.filter(slug="buildings-info", is_active=True).first()
    return render(request, "estate/buildingprojects.html", {"info_page": info_page})


def building_detail(request, slug):
    estate = get_object_or_404(Estate, slug=slug, is_active=True, kind="building")
    return _detail_response(request, estate)


def _vigor_whatsapp_url(text):
    """wa.me link to the company WhatsApp number (set in Site contact settings) with a ready message."""
    number = "2348091647093"
    try:
        digits = re.sub(r"\D", "", SiteSettings.get_solo().whatsapp_number or "")
        if digits:
            number = digits
    except Exception:
        pass
    return f"https://wa.me/{number}?{urlencode({'text': text})}"


def site_page(request, slug):
    page = get_object_or_404(SitePage, slug=slug, is_active=True)
    template = "estate/vigor.html" if page.slug == "vigor-partnership" else "estate/site_page.html"
    context = {"page": page}
    if page.slug == "vigor-partnership":
        whatsapp_text = request.session.pop("vigor_whatsapp_text", None)
        if whatsapp_text:
            context["vigor_whatsapp_url"] = _vigor_whatsapp_url(whatsapp_text)
        context["partnership_choices"] = VigorInquiry.PARTNERSHIP_CHOICES
        context["vigor_packages"] = VigorPackage.get_all()
    return render(request, template, context)


@require_POST
def vigor_inquiry_submit(request):
    """Handles public VIGOR partnership interest form submissions."""
    full_name = request.POST.get("full_name", "").strip()[:150]
    email = request.POST.get("email", "").strip()
    phone = request.POST.get("phone", "").strip()[:40]
    partnership_type = request.POST.get("partnership_type", "").strip()
    organization = request.POST.get("organization", "").strip()[:150]
    location = request.POST.get("location", "").strip()[:150]
    message = request.POST.get("message", "").strip()[:2000]

    valid_types = dict(VigorInquiry.PARTNERSHIP_CHOICES)
    apply_url = f"{reverse('vigor_partnership')}#apply"

    if not full_name or not email or not phone or partnership_type not in valid_types:
        messages.error(request, "Please fill in your name, email, phone number and select a partnership option.")
        return redirect(apply_url)

    inquiry = VigorInquiry.objects.create(
        full_name=full_name,
        email=email,
        phone=phone,
        partnership_type=partnership_type,
        organization=organization,
        location=location,
        message=message,
    )

    body = (
        f"New VIGOR Partnership Interest Submission\n\n"
        f"Name: {inquiry.full_name}\n"
        f"Email: {inquiry.email}\n"
        f"Phone: {inquiry.phone}\n"
        f"Partnership Window: {inquiry.get_partnership_type_display()}\n"
        f"Organization: {inquiry.organization or 'Not provided'}\n"
        f"Location: {inquiry.location or 'Not provided'}\n\n"
        f"Message:\n{inquiry.message or 'No additional message.'}\n"
    )
    send_mail(
        subject=f"New VIGOR Partnership Inquiry: {inquiry.get_partnership_type_display()} ({inquiry.full_name})",
        message=body,
        from_email=settings.EMAIL_HOST_USER,
        recipient_list=["info@vaticanprojects.com"],
        fail_silently=True,
    )

    whatsapp_text = (
        "Hello Vatican City Properties, I have just submitted a VIGOR partnership inquiry.\n\n"
        f"Name: {inquiry.full_name}\n"
        f"Email: {inquiry.email}\n"
        f"Phone: {inquiry.phone}\n"
        f"Partnership option: {inquiry.get_partnership_type_display()}\n"
        f"Organization: {inquiry.organization or 'Not provided'}\n"
        f"Location: {inquiry.location or 'Not provided'}\n"
        f"Message: {inquiry.message or 'No additional message.'}"
    )
    if request.POST.get("via") == "whatsapp":
        # Saved and emailed as usual, then straight into WhatsApp with the same details filled in.
        messages.success(request, f"Thank you, {inquiry.full_name}. Your interest has been received.")
        return redirect(_vigor_whatsapp_url(whatsapp_text))
    request.session["vigor_whatsapp_text"] = whatsapp_text
    messages.success(
        request,
        f"Thank you, {inquiry.full_name}. Your interest in {inquiry.get_partnership_type_display()} has been received. Our team will reach out to you shortly.",
    )
    return redirect(apply_url)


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
        "estates": Estate.objects.filter(kind="estate"),
        "pages": SitePage.objects.all(),
    })


@login_required
@admin_required
def buildings_manage(request):
    return render(request, "user/buildings_manage.html", {
        "buildings": Estate.objects.filter(kind="building"),
        "info_page": SitePage.objects.filter(slug="buildings-info").first(),
    })


def _manage_redirect(estate):
    return redirect("buildings_manage" if estate.is_building else "estates_manage")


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
    if estate.is_building:
        estate.bedrooms = p.get("bedrooms", "").strip()[:30]
        estate.bathrooms = p.get("bathrooms", "").strip()[:30]
        estate.building_size = p.get("building_size", "").strip()[:80]
        estate.status = p.get("status") if p.get("status") in ("available", "reserved", "sold") else "available"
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

    # update captions for existing media
    for m in estate.media.all():
        cap_key = f"media_caption_{m.id}"
        if cap_key in p:
            new_cap = p.get(cap_key, "").strip()[:200]
            if new_cap != m.caption:
                m.caption = new_cap
                m.save(update_fields=["caption"])

    # new pictures / flyers
    for kind, field in (("image", "pictures"), ("flyer", "flyers")):
        for f in request.FILES.getlist(field):
            EstateMedia.objects.create(estate=estate, kind=kind, file=f)


@login_required
@admin_required
def estate_create(request, kind="estate"):
    kind = "building" if kind == "building" else "estate"
    if request.method == "POST":
        if not request.POST.get("name", "").strip():
            messages.error(request, "Name is required.")
            return render(request, "user/estate_form.html", {
                "estate": None,
                "kind": kind,
                "starter_content": request.POST.get("content", ""),
            })
        estate = Estate(kind=kind)
        _save_estate_from_post(request, estate)
        messages.success(request, f"'{estate.name}' created.")
        return redirect("estate_edit", estate_id=estate.id)
    return render(request, "user/estate_form.html", {"estate": None, "kind": kind, "starter_content": ESTATE_STARTER})


@login_required
@admin_required
def building_create(request):
    return estate_create(request, kind="building")


@login_required
@admin_required
def estate_edit(request, estate_id):
    estate = get_object_or_404(Estate, id=estate_id)
    if request.method == "POST":
        if not request.POST.get("name", "").strip():
            messages.error(request, "Name is required.")
        else:
            _save_estate_from_post(request, estate)
            messages.success(request, f"'{estate.name}' saved.")
        return redirect("estate_edit", estate_id=estate.id)
    return render(request, "user/estate_form.html", {"estate": estate, "kind": estate.kind})


@login_required
@admin_required
@require_POST
def estate_delete(request, estate_id):
    estate = get_object_or_404(Estate, id=estate_id)
    name = estate.name
    response = _manage_redirect(estate)
    estate.delete()
    messages.success(request, f"'{name}' deleted.")
    return response


@login_required
@admin_required
@require_POST
def estate_toggle(request, estate_id):
    estate = get_object_or_404(Estate, id=estate_id)
    estate.is_active = not estate.is_active
    estate.save(update_fields=["is_active", "updated_at"])
    return _manage_redirect(estate)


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
        page.proposal_title = request.POST.get("proposal_title", "").strip()[:150]
        pf = request.FILES.get("proposal_file")
        if pf:
            if os.path.splitext(pf.name)[1].lower() not in {".pdf", ".doc", ".docx"}:
                messages.error(request, "Proposal must be a PDF, DOC or DOCX file. Nothing was saved.")
                return redirect("page_edit", slug=page.slug)
            if pf.size > 50 * 1024 * 1024:
                messages.error(request, "Proposal file must be under 50MB. Nothing was saved.")
                return redirect("page_edit", slug=page.slug)
            page.proposal_file = pf
        elif request.POST.get("remove_proposal_file"):
            page.proposal_file = None
        page.save()
        if page.slug == "vigor-partnership":
            for pkg in VigorPackage.get_all():
                new_title = request.POST.get(f"pkg_title_{pkg.slug}", "").strip()[:150]
                new_desc = request.POST.get(f"pkg_desc_{pkg.slug}", "").strip()
                if new_title:
                    pkg.title = new_title
                if new_desc:
                    pkg.description = new_desc
                pkg.save()
                if pkg.hero_key in VALID_KEYS:
                    hero, _ = PageHero.objects.get_or_create(key=pkg.hero_key)
                    if request.POST.get(f"reset_pkg_img_{pkg.slug}"):
                        if hero.image:
                            hero.image.delete(save=False)
                        hero.image = None
                        hero.save()
                    else:
                        img_file = request.FILES.get(f"pkg_img_{pkg.slug}")
                        if img_file:
                            ext = os.path.splitext(img_file.name)[1].lower()
                            if ext not in _ALLOWED_IMG:
                                messages.error(request, f"{pkg.title}: only jpg, png or webp images are allowed.")
                            else:
                                try:
                                    data = _optimise_hero(img_file)
                                except Exception:
                                    messages.error(request, f"{pkg.title}: that file could not be read as an image.")
                                else:
                                    if hero.image:
                                        hero.image.delete(save=False)
                                    hero.image.save(f"{pkg.hero_key}-{uuid.uuid4().hex[:8]}.jpg", data, save=True)
        messages.success(request, f"'{page.title}' saved.")
        return redirect("page_edit", slug=page.slug)
    inquiries_count = VigorInquiry.objects.count() if page.slug == "vigor-partnership" else 0
    vigor_packages = []
    if page.slug == "vigor-partnership":
        heroes = {h.key: h for h in PageHero.objects.filter(key__in=["vigor_developer", "vigor_investor", "vigor_landowner"])}
        for pkg in VigorPackage.get_all():
            h = heroes.get(pkg.hero_key)
            has_custom = bool(h and h.image)
            vigor_packages.append({
                "obj": pkg,
                "custom": has_custom,
                "image_url": h.image.url if has_custom else DEFAULTS.get(pkg.hero_key, ""),
            })
    return render(request, "user/page_form.html", {
        "page": page,
        "inquiries_count": inquiries_count,
        "vigor_packages": vigor_packages,
    })


@login_required
@admin_required
def vigor_inquiries(request):
    inquiries = VigorInquiry.objects.all()
    return render(request, "user/vigor_inquiries.html", {"inquiries": inquiries})


@login_required
@admin_required
def vigor_application(request, inquiry_id):
    inquiry = get_object_or_404(VigorInquiry, pk=inquiry_id)
    return render(request, "user/vigor_application.html", {"i": inquiry})


@login_required
@admin_required
def vigor_notification_count(request):
    response = JsonResponse({"count": VigorInquiry.objects.filter(reviewed=False).count()})
    response["Cache-Control"] = "no-store"
    return response


@login_required
@admin_required
@require_POST
def vigor_inquiry_review(request, inquiry_id):
    VigorInquiry.objects.filter(pk=inquiry_id).update(reviewed=True)
    return redirect("vigor_inquiries")


@login_required
@admin_required
@require_POST
def vigor_inquiry_delete(request, inquiry_id):
    inquiry = get_object_or_404(VigorInquiry, id=inquiry_id)
    inquiry.delete()
    messages.success(request, "Inquiry removed.")
    return redirect("vigor_inquiries")


# ---------------------------------------------------------------- dashboard: testimonials

@login_required
@admin_required
def testimonials_manage(request):
    return render(request, "user/testimonials_manage.html", {
        "testimonials": Testimonial.objects.all(),
    })


@login_required
@admin_required
@require_POST
def testimonial_save(request, testimonial_id=None):
    if testimonial_id:
        t = get_object_or_404(Testimonial, id=testimonial_id)
    else:
        t = Testimonial()
    quote = request.POST.get("quote", "").strip()
    if not quote:
        messages.error(request, "Please enter the client's testimonial quote.")
        return redirect("testimonials_manage")
    t.quote = quote
    t.author = request.POST.get("author", "").strip()[:120] or "Verified Client"
    t.role = request.POST.get("role", "").strip()[:120]
    t.is_active = "is_active" in request.POST
    try:
        t.order = int(request.POST.get("order") or 0)
    except ValueError:
        t.order = 0
    t.save()
    messages.success(request, "Testimonial saved.")
    return redirect("testimonials_manage")


@login_required
@admin_required
@require_POST
def testimonial_delete(request, testimonial_id):
    t = get_object_or_404(Testimonial, id=testimonial_id)
    t.delete()
    messages.success(request, "Testimonial deleted.")
    return redirect("testimonials_manage")


# ---------------------------------------------------------------- dashboard: addresses & phones

@login_required
@admin_required
def site_contact_manage(request):
    site_info = SiteSettings.get_solo()
    if request.method == "POST":
        site_info.locations_text = request.POST.get("locations_text", "").strip()[:200] or site_info.locations_text
        site_info.head_office_address = request.POST.get("head_office_address", "").strip()[:300] or site_info.head_office_address
        site_info.primary_phone = request.POST.get("primary_phone", "").strip()[:40] or site_info.primary_phone
        site_info.secondary_phone = request.POST.get("secondary_phone", "").strip()[:40]
        site_info.whatsapp_number = re.sub(r"\D+", "", request.POST.get("whatsapp_number", ""))[:30] or site_info.whatsapp_number
        site_info.email = request.POST.get("email", "").strip() or site_info.email
        site_info.inspection_hours = request.POST.get("inspection_hours", "").strip()[:150] or site_info.inspection_hours
        site_info.save()
        messages.success(request, "Site contact details updated.")
        return redirect("site_contact_manage")
    return render(request, "user/site_contact_manage.html", {
        "site_info": site_info,
        "offices": OfficeLocation.objects.all(),
    })


@login_required
@admin_required
@require_POST
def office_save(request, office_id=None):
    if office_id:
        office = get_object_or_404(OfficeLocation, id=office_id)
    else:
        office = OfficeLocation()
    name = request.POST.get("name", "").strip()[:120]
    address = request.POST.get("address", "").strip()[:350]
    phone = request.POST.get("phone", "").strip()[:40]
    if not name or not address:
        messages.error(request, "Office name and address are required.")
        return redirect("site_contact_manage")
    office.name = name
    office.label = request.POST.get("label", "").strip()[:60] or "Branch Office"
    office.address = address
    office.phone = phone
    office.is_head_office = "is_head_office" in request.POST
    office.is_active = "is_active" in request.POST
    try:
        office.order = int(request.POST.get("order") or 0)
    except ValueError:
        office.order = 0
    office.save()
    messages.success(request, f"Office '{office.name}' saved.")
    return redirect("site_contact_manage")


@login_required
@admin_required
@require_POST
def office_delete(request, office_id):
    office = get_object_or_404(OfficeLocation, id=office_id)
    office.delete()
    messages.success(request, "Office deleted.")
    return redirect("site_contact_manage")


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
