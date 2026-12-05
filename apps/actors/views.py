from django.core.paginator import Paginator
from django.db.models import Avg, Count, Q
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_GET

from apps.movies.models import Movie

from .models import Actor, Award


@require_GET
def actor_detail(request, pk):

    # Actor information and career statistics

    actor = get_object_or_404(
        Actor.objects.annotate(
            movie_count=Count(
                "movies",
                distinct=True,
            ),
            award_wins=Count(
                "awards",
                filter=Q(
                    awards__result=Award.Result.WON,
                ),
                distinct=True,
            ),
            nomination_count=Count(
                "awards",
                distinct=True,
            ),
        ),
        pk=pk,
    )

    # Actor filmography

    movies = (
        Movie.objects
        .filter(cast=actor)
        .prefetch_related("categories")
        .annotate(
            average_score=Avg("reviews__score"),
            review_count=Count(
                "reviews",
                distinct=True,
            ),
        )
        .order_by(
            "-release_year",
            "title",
            "pk",
        )
        .distinct()
    )

    # Actor characters

    cast_roles = actor.cast_roles.select_related(
        "movie",
    ).order_by(
        "-movie__release_year",
        "movie__title",
        "character_name",
    )

    awards = actor.awards.select_related(
        "movie",
    ).order_by(
        "-year",
        "award_name",
        "pk",
    )

    context = {
        "actor": actor,
        "movies": movies,
        "cast_roles": cast_roles,
        "awards": awards,
    }

    return render(
        request,
        "actors/actor_detail.html",
        context,
    )
