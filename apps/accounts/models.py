from django.conf import settings
from django.core.validators import URLValidator
from django.db import models

from .validators import (
    calculate_age,
    validate_date_of_birth,
)


class Profile(models.Model):

    class Gender(models.TextChoices):

        MALE = "male", "Male"

        FEMALE = "female", "Female"

        PREFER_NOT_TO_SAY = (
            "prefer_not_to_say",
            "Prefer not to say",
        )

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )

    avatar = models.ImageField(
        upload_to="users/avatars/",
        blank=True,
    )

    cover_image = models.ImageField(
        upload_to="users/covers/",
        blank=True,
    )

    bio = models.TextField(
        max_length=500,
        blank=True,
    )

    date_of_birth = models.DateField(
        null=True,
        blank=True,
        validators=[validate_date_of_birth],
    )

    gender = models.CharField(
        max_length=20,
        choices=Gender.choices,
        blank=True,
    )

    favorite_genres = models.ManyToManyField(
        "movies.Category",
        related_name="favorite_genre_profiles",
        blank=True,
    )

    favorite_movies = models.ManyToManyField(
        "movies.Movie",
        related_name="favorite_movie_profiles",
        blank=True,
    )

    website = models.URLField(
        max_length=500,
        blank=True,
        validators=[
            URLValidator(
                schemes=["http", "https"]
            )
        ],
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    @property
    def age(self):

        return calculate_age(self.date_of_birth)

    @property
    def is_minor(self):

        age = self.age

        return age is not None and age < 18

    @property
    def can_show_public_profile(self):
        age = self.age
        return (
            self.user.is_active
            and age is not None
            and age >= 18
        )

    def __str__(self):

        return f"{self.user.username}'s Profile"