from django.db.models import Exists, OuterRef, Q
from django.shortcuts import get_object_or_404, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET

from apps.accounts.permissions import filter_movies_by_age
from apps.core.pagination import paginate_queryset
from apps.movies.models import Movie
from apps.movies.querysets import with_movie_cards

from .models import Actor, Award
from .querysets import with_actor_statistics

@never_cache
@require_GET
def actor_list(request):

    query = request.GET.get("q", "").strip()

    selected_nationality = request.GET.get(
        "nationality", ""
    ).strip()

    selected_gender = request.GET.get(
        "gender", ""
    )

    selected_profession = request.GET.get(
        "profession", ""
    ).strip()

    selected_sort = request.GET.get(
        "sort", "name_asc"
    )

    actors = with_actor_statistics(
        Actor.objects.all()
    )

    filters = Q()

    if query:
        filters &= (
            Q(name__icontains=query)
            | Q(full_name__icontains=query)
        )

    if selected_nationality:
        filters &= Q(
            nationality__iexact=selected_nationality
        )

    if selected_gender in Actor.Gender.values:
        filters &= Q(
            gender=selected_gender
        )

    if selected_profession:
        filters &= Q(
            profession__iexact=selected_profession
        )

    actors = actors.filter(filters)

    sorting_options = {

        "name_asc": [
            "name", "pk",
        ],

        "name_desc": [
            "-name", "pk",
        ],

        "most_awarded": [
            "-award_wins",
            "-nomination_count",
            "name",
            "pk",
        ],

        "most_nominated": [
            "-nomination_count",
            "-award_wins",
            "name",
            "pk",
        ],

        "most_movies": [
            "-movie_count",
            "name",
            "pk",
        ],

        "recently_added": [
            "-pk",
        ],

    }

    if selected_sort not in sorting_options:

        selected_sort = "name_asc"

    actors = actors.order_by(
        *sorting_options[selected_sort]
    )

    nationalities = (
        Actor.objects
        .exclude(nationality="")
        .order_by("nationality")
        .values_list("nationality", flat=True)
        .distinct()
    )

    professions = (
        Actor.objects
        .exclude(profession="")
        .order_by("profession")
        .values_list("profession", flat=True)
        .distinct()
    )

    page_obj, page_range = paginate_queryset(
        request,
        actors,
        per_page=12,
    )

    context = {

        "actors": page_obj.object_list,

        "page_obj": page_obj,

        "page_range": page_range,

        "total_results": page_obj.paginator.count,

        "total_actors": Actor.objects.count(),

        "nationalities": nationalities,

        "professions": professions,

        "genders": Actor.Gender.choices,

        "query": query,

        "selected_nationality": selected_nationality,

        "selected_gender": selected_gender,

        "selected_profession": selected_profession,

        "selected_sort": selected_sort,

    }

    return render(
        request,
        "actors/actor_list.html",
        context,
    )
@never_cache
@require_GET
def actor_detail(request, pk):

    actor = get_object_or_404(
        with_actor_statistics(
            Actor.objects.all()
        ),
        pk=pk,
    )

    available_movies = filter_movies_by_age(
        Movie.objects.all(),
        request.user,
    )

    cast_matches = Movie.cast.through.objects.filter(
        movie_id=OuterRef("pk"),
        actor_id=actor.pk,
    )

    movies = with_movie_cards(
        available_movies.filter(
            Exists(cast_matches)
        )
    ).order_by(
        "-release_year",
        "title",
        "pk",
    )

    cast_roles = actor.cast_roles.filter(
        movie__in=available_movies,
    ).order_by(
        "movie_id",
        "character_name",
        "pk",
    )

    roles_by_movie = {}

    for role in cast_roles:

        roles_by_movie.setdefault(
            role.movie_id,
            [],
        ).append(
            role.character_name,
        )

    filmography = []

    for movie in movies:

        filmography.append({

            "movie": movie,

            "characters": roles_by_movie.get(
                movie.pk,
                [],
            ),

        })

    awards = actor.awards.filter(
        Q(movie__isnull=True)
        | Q(movie__in=available_movies)
    ).select_related(
        "movie",
        "actor",
    ).order_by(
        "-year",
        "award_name",
        "pk",
    )

    context = {

        "actor": actor,

        "filmography": filmography,

        "awards": awards,

    }

    return render(
        request,
        "actors/actor_detail.html",
        context,
    )