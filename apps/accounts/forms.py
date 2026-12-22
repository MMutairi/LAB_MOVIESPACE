from django import forms
from django.contrib.auth.forms import (
    AuthenticationForm,
    PasswordChangeForm,
    UserCreationForm,
)
from django.contrib.auth.models import User
from django.utils import timezone

from .image_utils import process_profile_image
from .models import Profile
from .validators import (
    validate_date_of_birth,
    validate_unique_email,
)

class BootstrapFormMixin:

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        for field in self.fields.values():

            if isinstance(
                field.widget,
                forms.CheckboxSelectMultiple,
            ):
                continue

            css_class = (
                "form-select"
                if isinstance(field.widget, forms.Select)
                else "form-control"
            )

            field.widget.attrs["class"] = css_class
class RegisterForm(
    BootstrapFormMixin,
    UserCreationForm,
):

    first_name = forms.CharField(
        min_length=2,
        max_length=150,
        required=True,
    )

    last_name = forms.CharField(
        min_length=2,
        max_length=150,
        required=True,
    )

    email = forms.EmailField(
        required=True,
    )

    date_of_birth = forms.DateField(
        required=False,
        validators=[validate_date_of_birth],
        widget=forms.DateInput(
            format="%Y-%m-%d",
            attrs={"type": "date"},
        ),
        help_text="Optional. Used to determine profile visibility.",
    )

    class Meta:
        model = User

        fields = (
            "first_name",
            "last_name",
            "username",
            "email",
            "date_of_birth",
            "password1",
            "password2",
        )

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields["date_of_birth"].widget.attrs[
            "max"
        ] = timezone.localdate().isoformat()

    def clean_email(self):
        return validate_unique_email(
            self.cleaned_data["email"]
        )
class LoginForm(
    BootstrapFormMixin,
    AuthenticationForm,
):

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields["username"].widget.attrs.update({
            "placeholder": "Enter your username",
        })

        self.fields["password"].widget.attrs.update({
            "placeholder": "Enter your password",
        })
class UserUpdateForm(
    BootstrapFormMixin,
    forms.ModelForm,
):

    first_name = forms.CharField(
        min_length=2,
        max_length=150,
        required=True,
    )

    last_name = forms.CharField(
        min_length=2,
        max_length=150,
        required=True,
    )

    email = forms.EmailField(
        required=True,
    )

    class Meta:
        model = User

        fields = (
            "first_name",
            "last_name",
            "username",
            "email",
        )

    def clean_email(self):
        return validate_unique_email(
            self.cleaned_data["email"],
            exclude_user_id=self.instance.pk,
        )
class ProfileUpdateForm(
    BootstrapFormMixin,
    forms.ModelForm,
):

    class Meta:
        model = Profile

        fields = (
            "avatar",
            "cover_image",
            "bio",
            "date_of_birth",
            "gender",
            "favorite_genres",
            "website",
        )

        widgets = {

            "avatar": forms.ClearableFileInput(
                attrs={"accept": "image/*"},
            ),

            "cover_image": forms.ClearableFileInput(
                attrs={"accept": "image/*"},
            ),

            "bio": forms.Textarea(
                attrs={
                    "rows": 4,
                    "maxlength": 500,
                    "placeholder": "Tell us about yourself...",
                },
            ),

            "date_of_birth": forms.DateInput(
                format="%Y-%m-%d",
                attrs={"type": "date"},
            ),

            "favorite_genres": (
                forms.CheckboxSelectMultiple()
            ),

            "website": forms.URLInput(
                attrs={
                    "placeholder": "https://example.com",
                },
            ),

        }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        birth_field = self.fields["date_of_birth"]

        birth_field.required = False
        birth_field.help_text = (
            "Optional. Profiles with no date of birth remain private."
        )

        birth_field.widget.attrs[
            "max"
        ] = timezone.localdate().isoformat()

        if self.instance.date_of_birth:

            birth_field.disabled = True

            birth_field.help_text = (
                "Date of birth cannot be changed."
            )

    def clean_avatar(self):
        return process_profile_image(
            self.cleaned_data.get("avatar"),
            max_size=5,
            dimensions=(1024, 1024),
        )

    def clean_cover_image(self):
        return process_profile_image(
            self.cleaned_data.get("cover_image"),
            max_size=10,
            dimensions=(2400, 1600),
        )


class UserPasswordChangeForm(
    BootstrapFormMixin,
    PasswordChangeForm,
):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        placeholders = {
            "old_password": "Enter current password",
            "new_password1": "Enter new password",
            "new_password2": "Confirm new password",
        }

        for name, placeholder in placeholders.items():
            self.fields[name].widget.attrs.update({
                "placeholder": placeholder,
            })