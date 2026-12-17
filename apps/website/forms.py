from datetime import date

from django import forms
from django.core.exceptions import ValidationError

from apps.core.photos import validate_photo_size

YEAR_FLOOR = 1800

PHOTO_HELP = (
    "JPEG, PNG or WebP up to 2 MB. It is shrunk to at most 1600 px on the "
    "longest side. Wide pictures work best for the hero."
)
ABOUT_PHOTO_HELP = (
    "JPEG, PNG or WebP up to 2 MB. It is shrunk to at most 1600 px on the "
    "longest side."
)


class WebsiteSettingsForm(forms.Form):
    headline = forms.CharField(
        max_length=200, required=False,
        help_text="The big heading at the top of your public home page. Empty shows the school name.",
    )
    tagline = forms.CharField(
        max_length=255, required=False,
        help_text="One sentence under the heading.",
    )
    about = forms.CharField(
        widget=forms.Textarea(attrs={"rows": 4}), required=False,
        help_text="A few sentences about the school for the About section.",
    )
    admissions_text = forms.CharField(
        widget=forms.Textarea(attrs={"rows": 5}), required=False,
        label="Admissions information",
        help_text=(
            "Shown on the public Admissions page — how to apply, what to "
            "bring and any requirements. Leave empty to show only the "
            "class list and school office details."
        ),
    )
    hero_photo = forms.FileField(
        required=False, validators=[validate_photo_size], help_text=PHOTO_HELP,
    )
    about_photo = forms.FileField(
        required=False, validators=[validate_photo_size], help_text=ABOUT_PHOTO_HELP,
    )
    motto = forms.CharField(
        max_length=200, required=False,
        help_text="Shown above the headline, e.g. Knowledge and Character.",
    )
    founded_year = forms.IntegerField(
        required=False, min_value=YEAR_FLOOR,
        help_text="Year the school was founded. Leave empty to hide the card.",
    )
    address = forms.CharField(
        widget=forms.Textarea(attrs={"rows": 2}), required=False,
        help_text="Shown on the public Contact card.",
    )
    phone = forms.CharField(max_length=20, required=False)
    email = forms.EmailField(required=False)

    def clean_founded_year(self):
        year = self.cleaned_data.get("founded_year")
        if year is not None and year > date.today().year:
            raise ValidationError("The founding year cannot be in the future.")
        return year


class GalleryPhotoForm(forms.Form):
    caption = forms.CharField(
        max_length=200, required=False,
        help_text=(
            "Short description under the picture. Do not put children's names "
            "in captions."
        ),
    )
    is_published = forms.BooleanField(
        required=False, label="Show on the public website",
        help_text="Untick to hide the picture from visitors. It stays here.",
    )


class NewsPostForm(forms.Form):
    title = forms.CharField(
        max_length=200, label="Headline",
        help_text="Short title shown in Latest news and at the top of the post.",
    )
    body = forms.CharField(
        widget=forms.Textarea(attrs={"rows": 8}), label="News text",
        help_text="Plain text. Leave a blank line to start a new paragraph.",
    )
    is_published = forms.BooleanField(
        required=False, label="Show on the public website",
        help_text=(
            "Untick to hide the post from visitors. It stays here."
        ),
    )
