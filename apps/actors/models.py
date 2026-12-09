from django.core.exceptions import ValidationError
from django.core.validators import (
    MaxValueValidator,
    MinValueValidator,
)
from django.db import models
from django.utils import timezone


class Actor(models.Model):

    class Gender(models.TextChoices):
        MALE = "male", "Male"
        FEMALE = "female", "Female"
        OTHER = "other", "Other"

    name = models.CharField(max_length=255)
    full_name = models.CharField(max_length=255, blank=True)

    bio = models.TextField()

    avatar = models.ImageField(
        upload_to="actors/avatars/"
    )

    date_of_birth = models.DateField()

    date_of_death = models.DateField(
        null=True,
        blank=True,
    )

    birthplace = models.CharField(
        max_length=255,
        blank=True,
    )

    nationality = models.CharField(max_length=100)

    gender = models.CharField(
        max_length=20,
        choices=Gender.choices,
        blank=True,
    )

    profession = models.CharField(
        max_length=100,
        blank=True,
    )

    @property
    def age(self):
        if not self.date_of_birth:
            return None

        end_date = self.date_of_death or timezone.localdate()

        return (
            end_date.year
            - self.date_of_birth.year
            - (
                (end_date.month, end_date.day)
                < (
                    self.date_of_birth.month,
                    self.date_of_birth.day,
                )
            )
        )

    def clean(self):
        super().clean()

        today = timezone.localdate()
        errors = {}

        if self.date_of_birth and self.date_of_birth > today:
            errors["date_of_birth"] = (
                "Date of birth cannot be in the future."
            )

        if self.date_of_death:
            if self.date_of_death > today:
                errors["date_of_death"] = (
                    "Date of death cannot be in the future."
                )

            elif (
                self.date_of_birth
                and self.date_of_death < self.date_of_birth
            ):
                errors["date_of_death"] = (
                    "Date of death cannot be before birth."
                )

        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return self.name

    class Meta:
        ordering = [
            "name",
            "id",
        ]
        indexes = [
            models.Index(
                fields=[
                    "name",
                    "id",
                ],
                name="actor_name_order_idx",
            ),
        ]


class Award(models.Model):

    class Result(models.TextChoices):
        WON = "won", "Won"
        NOMINATED = "nominated", "Nominated"

    actor = models.ForeignKey(
        Actor,
        on_delete=models.CASCADE,
        related_name="awards",
    )

    movie = models.ForeignKey(
        "movies.Movie",
        on_delete=models.SET_NULL,
        related_name="actor_awards",
        null=True,
        blank=True,
    )

    award_name = models.CharField(max_length=150)

    category = models.CharField(max_length=150)

    year = models.PositiveSmallIntegerField(
        validators=[
            MinValueValidator(1888),
            MaxValueValidator(2100),
        ]
    )

    result = models.CharField(
        max_length=20,
        choices=Result.choices,
    )

    def __str__(self):
        return (
            f"{self.actor.name} - "
            f"{self.award_name} ({self.year})"
        )

    class Meta:
        ordering = ["-year", "id"]  # noqa: RUF012

        constraints = [  # noqa: RUF012
            models.CheckConstraint(
                condition=models.Q(
                    result__in=["won", "nominated"]
                ),
                name="valid_award_result",
            )
        ]