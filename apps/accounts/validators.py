from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.utils import timezone

MINIMUM_AGE = 6


def calculate_age(date_of_birth):

    if date_of_birth is None:
        return None

    today = timezone.localdate()

    age = today.year - date_of_birth.year

    if (today.month, today.day) < (
        date_of_birth.month,
        date_of_birth.day,
    ):
        age -= 1

    return age


def validate_date_of_birth(value):

    if value is None:
        return

    if value > timezone.localdate():

        raise ValidationError(
            "Date of birth cannot be in the future."
        )

    if calculate_age(value) < MINIMUM_AGE:

        raise ValidationError(
            "You must be at least 6 years old "
            "to register on MovieSpace."
        )


def validate_unique_email(email, exclude_user_id=None):

    email = email.strip().lower()
    User = get_user_model()
    users = User.objects.filter(
        email__iexact=email,
    )
    if exclude_user_id is not None:
        users = users.exclude(
            pk=exclude_user_id,
        )
    if users.exists():
        raise ValidationError(
            "This email address is already registered."
        )
    return email