from django.db.models import Count, Q

from .models import Award


def with_actor_statistics(queryset):

    return queryset.annotate(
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
    )