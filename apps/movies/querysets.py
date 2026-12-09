from django.db.models import Avg, Count


def with_movie_ratings(queryset):

    return queryset.annotate(
        average_score=Avg("reviews__score"),
        review_count=Count(
            "reviews",
            distinct=True,
        ),
    )


def with_movie_cards(queryset):

    return with_movie_ratings(
        queryset
    ).prefetch_related(
        "categories",
    )