# ruff: noqa: RUF012

from django import forms

from .models import Actor, Award


class ActorForm(forms.ModelForm):

    class Meta:
        model = Actor

        fields = [
            "name",
            "full_name",
            "bio",
            "avatar",
            "date_of_birth",
            "date_of_death",
            "birthplace",
            "nationality",
            "gender",
            "profession",
        ]

        widgets = {
            "name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Actor name",
            }),

            "full_name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Full name",
            }),

            "bio": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 5,
                "placeholder": "Write the actor biography...",
            }),

            "avatar": forms.ClearableFileInput(attrs={
                "class": "form-control",
                "accept": "image/*",
            }),

            "date_of_birth": forms.DateInput(
                format="%Y-%m-%d",
                attrs={
                    "class": "form-control",
                    "type": "date",
                },
            ),

            "date_of_death": forms.DateInput(
                format="%Y-%m-%d",
                attrs={
                    "class": "form-control",
                    "type": "date",
                },
            ),

            "birthplace": forms.TextInput(attrs={
                "class": "form-control",
            }),

            "nationality": forms.TextInput(attrs={
                "class": "form-control",
            }),

            "gender": forms.Select(attrs={
                "class": "form-select",
            }),

            "profession": forms.TextInput(attrs={
                "class": "form-control",
            }),
        }


class AwardForm(forms.ModelForm):

    class Meta:
        model = Award

        fields = [
            "actor",
            "movie",
            "award_name",
            "category",
            "year",
            "result",
        ]

        widgets = {
            "actor": forms.Select(attrs={
                "class": "form-select",
            }),

            "movie": forms.Select(attrs={
                "class": "form-select",
            }),

            "award_name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Academy Awards",
            }),

            "category": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Best Actor",
            }),

            "year": forms.NumberInput(attrs={
                "class": "form-control",
                "min": 1888,
                "max": 2100,
            }),

            "result": forms.Select(attrs={
                "class": "form-select",
            }),
        }

    def clean(self):
        cleaned_data = super().clean()

        required_fields = [
            "actor",
            "award_name",
            "category",
            "year",
        ]

        if not all(
            field in cleaned_data
            for field in required_fields
        ):
            return cleaned_data

        existing_awards = Award.objects.filter(
            actor=cleaned_data["actor"],
            movie=cleaned_data.get("movie"),
            award_name__iexact=cleaned_data["award_name"],
            category__iexact=cleaned_data["category"],
            year=cleaned_data["year"],
        )

        if self.instance.pk:
            existing_awards = existing_awards.exclude(
                pk=self.instance.pk
            )

        if existing_awards.exists():
            raise forms.ValidationError(
                "This award record already exists."
            )

        return cleaned_data