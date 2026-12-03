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

    class Meta:
        model = Review

        fields = [
            "text",
            "score",
        ]

        widgets = {
            "text": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 4,
                "placeholder": "Share your thoughts...",
            }),

            "score": forms.RadioSelect(attrs={
                "class": "rating-input",
            }),
        }


CastFormSet = inlineformset_factory(
    Movie,
    Cast,
    form=CastForm,
    extra=1,
    can_delete=True,
)
