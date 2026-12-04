# ruff: noqa: RUF012

from django import forms
from django.forms import inlineformset_factory

from .models import Cast, Movie, MovieImage, Review


class MovieForm(forms.ModelForm):

    class Meta:
        model = Movie

        fields = [
            "title",
            "description",
            "release_year",
            "categories",
            "age_rating",
            "duration",
            "director",
            "featured_image",
            "trailer_url",
            "awards_won",
            "award_nominations",
        ]

        help_texts = {
            "categories": "Select one or more categories.",
        }

        widgets = {
            "title": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Movie title",
            }),

            "description": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 5,
                "placeholder": "Enter the movie storyline...",
            }),

            "release_year": forms.NumberInput(attrs={
                "class": "form-control",
                "min": 1888,
                "max": 2100,
            }),

            "categories": forms.CheckboxSelectMultiple(),

            "age_rating": forms.Select(attrs={
                "class": "form-select",
            }),

            "duration": forms.NumberInput(attrs={
                "class": "form-control",
                "min": 1,
                "placeholder": "Duration in minutes",
            }),

            "director": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Director name",
            }),

            "featured_image": forms.ClearableFileInput(attrs={
                "class": "form-control",
                "accept": "image/*",
            }),

            "trailer_url": forms.URLInput(attrs={
                "class": "form-control",
                "placeholder": "https://...",
            }),

            "awards_won": forms.NumberInput(attrs={
                "class": "form-control",
                "min": 0,
            }),

            "award_nominations": forms.NumberInput(attrs={
                "class": "form-control",
                "min": 0,
            }),
        }


class CastForm(forms.ModelForm):

    class Meta:
        model = Cast

        fields = [
            "actor",
            "character_name",
        ]

        widgets = {
            "actor": forms.Select(attrs={
                "class": "form-select",
            }),

            "character_name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Character name",
            }),
        }


class MovieImageForm(forms.ModelForm):

    class Meta:
        model = MovieImage

        fields = [
            "image",
        ]

        widgets = {
            "image": forms.ClearableFileInput(attrs={
                "class": "form-control",
                "accept": "image/*",
            }),
        }


class ReviewForm(forms.ModelForm):

    score = forms.TypedChoiceField(
        choices=[
            (1, "Poor"),
            (2, "Fair"),
            (3, "Good"),
            (4, "Very Good"),
            (5, "Excellent"),
        ],
        coerce=int,
        widget=forms.RadioSelect(attrs={
            "class": "rating-input",
        }),
        label="Your Rating",
    )

    class Meta:
        model = Review

        fields = [
            "score",
            "text",
        ]

        widgets = {
            "text": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 5,
                "placeholder": "Share your thoughts...",
                "maxlength": 2000,
                "id": "reviewText",
            }),
        }

        labels = {
            "text": "Your Review",
        }

    def clean_text(self):

        text = self.cleaned_data["text"].strip()

        if len(text) < 10:
            raise forms.ValidationError(
                "Your review must contain at least 10 characters."
            )

        if len(text) > 2000:
            raise forms.ValidationError(
                "Your review cannot exceed 2000 characters."
            )

        return text


CastFormSet = inlineformset_factory(
    Movie,
    Cast,
    form=CastForm,
    extra=1,
    can_delete=True,
)