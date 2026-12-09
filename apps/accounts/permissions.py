from apps.movies.models import Movie

AGE_LIMITS = {
    Movie.AgeRating.GENERAL: 0,
    Movie.AgeRating.PARENTAL_GUIDANCE: 6,
    Movie.AgeRating.AGE_7: 7,
    Movie.AgeRating.AGE_13: 13,
    Movie.AgeRating.AGE_16: 16,
    Movie.AgeRating.AGE_18: 18,
}


def get_user_age(user):

    if not user.is_authenticated:
        return None

    profile = getattr(user, "profile", None)

    if profile is None:
        return None

    return profile.age


def get_allowed_age_ratings(user):

    age = get_user_age(user)

    if age is None or age < 6:

        return [Movie.AgeRating.GENERAL]

    return [
        rating
        for rating, minimum_age in AGE_LIMITS.items()
        if age >= minimum_age
    ]


def filter_movies_by_age(queryset, user):

    return queryset.filter(
        age_rating__in=get_allowed_age_ratings(user)
    )


def can_access_movie(user, movie):

    return (
        movie.age_rating
        in get_allowed_age_ratings(user)
    )