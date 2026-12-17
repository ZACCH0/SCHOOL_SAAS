from django.contrib import messages
from django.core.exceptions import ValidationError
from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_safe

from apps.schools.permissions import MANAGE_STRUCTURE_ROLES, role_required

from .forms import WebsiteSettingsForm
from .selectors import public_home_context, public_school
from .services import update_website_settings

manager_only = role_required(*MANAGE_STRUCTURE_ROLES)

INITIAL_FIELDS = (
    "headline", "tagline", "about", "motto", "founded_year",
    "address", "phone", "email",
)


@require_safe
def school_home(request, slug):
    """The public home page of one active school. No login, no private data."""
    school = public_school(slug)
    if school is None:
        raise Http404("No such school.")
    return render(request, "public/school_home.html", public_home_context(school))


@manager_only
def settings_page(request):
    """Owner/admin: edit the text, contact details and pictures of their public page."""
    school = request.school
    initial = {name: getattr(school, name) for name in INITIAL_FIELDS}
    form = WebsiteSettingsForm(
        request.POST or None, request.FILES or None, initial=initial
    )
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        try:
            changes = update_website_settings(
                request,
                fields=data,
                hero_photo=data.get("hero_photo"),
                about_photo=data.get("about_photo"),
            )
        except ValidationError as exc:
            form.add_error(None, exc)
        else:
            if changes:
                messages.success(request, "Website page updated.")
            else:
                messages.info(request, "Nothing changed.")
            return redirect("website:settings")
    return render(
        request,
        "website/settings.html",
        {
            "form": form,
            "school": school,
            "public_url": reverse("public:home", args=[school.slug]),
        },
    )
