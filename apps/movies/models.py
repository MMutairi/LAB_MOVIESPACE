from django.conf import settings
from django.core.validators import (
    MaxValueValidator,
    MinValueValidator,
)
from django.db import models


class Category(models.Model):

    name = models.CharField(
        max_length=50,
        unique=True,
    )

    slug = models.SlugField(
        max_length=50,
        unique=True,
    )

    def __str__(self):
        return self.name

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "Categories"


class Movie(models.Model):

    class AgeRating(models.TextChoices):
        GENERAL = "G", "G"
        PARENTAL_GUIDANCE = "PG", "PG"
        AGE_7 = "7+", "7+"
        AGE_13 = "13+", "13+"
        AGE_16 = "16+", "16+"
        AGE_18 = "18+", "18+"

    title = models.CharField(max_length=255)

    description = models.TextField()

    release_year = models.PositiveSmallIntegerField(
        validators=[
            MinValueValidator(1888),
            MaxValueValidator(2100),
        ]
    )

    categories = models.ManyToManyField(
        Category,
        related_name="movies",
    )

    age_rating = models.CharField(
        max_length=10,
        choices=AgeRating.choices,
    )

    duration = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1)],
        help_text="Movie duration in minutes.",
    )

    director = models.CharField(max_length=255)

    featured_image = models.ImageField(
        upload_to="movies/posters/"
    )

    trailer_url = models.URLField(
        max_length=500,
        blank=True,
    )

    awards_won = models.PositiveIntegerField(default=0)

    award_nominations = models.PositiveIntegerField(default=0)

    cast = models.ManyToManyField(
        "actors.Actor",
        through="Cast",
        related_name="movies",
        blank=True,
    )

    def __str__(self):
        return f"{self.title} ({self.release_year})"

    class Meta:
        ordering = [
            "-release_year",
            "title",
            "id",
        ]
        indexes = [
            models.Index(
                fields=[
                    "-release_year",
                    "title",
                    "id",
                ],
                name="movie_release_order_idx",
            ),
            models.Index(
                fields=[
                    "age_rating",
                    "-release_year",
                ],
                name="movie_age_year_idx",
            ),
        ]
    gallery_images = None  # noqa: RUF012


class Cast(models.Model):

    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name="cast_members",
    )

    actor = models.ForeignKey(
        "actors.Actor",
        on_delete=models.CASCADE,
        related_name="cast_roles",
    )

    character_name = models.CharField(max_length=255)

    def __str__(self):
        return (
            f"{self.actor.name} as "
            f"{self.character_name} in {self.movie.title}"
        )

    class Meta:
        verbose_name_plural = "Cast members"

        constraints = [  # noqa: RUF012
            models.UniqueConstraint(
                fields=[
                    "movie",
                    "actor",
                    "character_name",
                ],
                name="unique_movie_actor_character",
            )
        ]


class Review(models.Model):

    class Score(models.IntegerChoices):
        ONE = 1, "1 - Poor"
        TWO = 2, "2 - Below Average"
        THREE = 3, "3 - Average"
        FOUR = 4, "4 - Very Good"
        FIVE = 5, "5 - Excellent"

    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name="reviews",
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="reviews",
        null=True,
        blank=True,
    )

    text = models.TextField()

    score = models.PositiveSmallIntegerField(
        choices=Score.choices,
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5),
        ],
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    @property
    def public_reviewer_profile(self):
        if not self.user_id:
            return None
        profile = getattr(
            self.user,
            "profile",
            None,
        )
        if (
            profile is not None
            and profile.can_show_public_profile
        ):
            return profile
        return None

    @property
    def reviewer_name(self):
        if not self.user_id:
            return "MovieSpace Visitor"
        if self.public_reviewer_profile:
            return (
                self.user.get_full_name()
                or self.user.username
            )
        return "MovieSpace Member"

    def __str__(self):
        return f"{self.movie.title} - {self.score}/5"

    class Meta:
        ordering = ["-created_at", "-id"]  # noqa: RUF012

        indexes = [
            models.Index(
                fields=[
                    "-created_at",
                    "-id",
                ],
                name="review_latest_idx",
            ),
            models.Index(
                fields=[
                    "movie",
                    "-created_at",
                    "-id",
                ],
                name="review_movie_latest_idx",
            ),
        ]

        constraints = [  # noqa: RUF012
            models.CheckConstraint(
                condition=models.Q(
                    score__gte=1,
                    score__lte=5,
                ),
                name="valid_review_score",
            )
        ]


class MovieImage(models.Model):

    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name="gallery_images",
    )

    image = models.ImageField(
        upload_to="movies/gallery/"
    )

    def __str__(self):
        return f"{self.movie.title} - Image {self.pk}"

    class Meta:
        ordering = ["id"]  # noqa: RUF012
