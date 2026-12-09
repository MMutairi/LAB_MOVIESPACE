from django.shortcuts import render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET

from apps.actors.models import Actor, Award
from apps.actors.querysets import with_actor_statistics
from apps.accounts.permissions import filter_movies_by_age
from apps.movies.models import Movie, Review
from apps.movies.querysets import with_movie_cards


@never_cache
@require_GET
def home(request):

    available_movies = filter_movies_by_age(
        Movie.objects.all(),
        request.user,
    )

    movies = with_movie_cards(
        available_movies
    )

    # Top 3 rated movies
    top_movies = list(
        movies.filter(
            review_count__gt=0,
        ).order_by(
            "-average_score",
            "-review_count",
            "-release_year",
            "title",
            "pk",
        )[:3]
    )

    # Recently added movies
    recent_movies = list(
        movies.order_by(
            "-pk",
        )[:6]
    )

    # Featured movie
    featured_movie = (
        top_movies[0]
        if top_movies
        else recent_movies[0]
        if recent_movies
        else None
    )

    # Top 3 actors based on awards won
    top_actors = with_actor_statistics(
        Actor.objects.all()
    ).order_by(
        "-award_wins",
        "-nomination_count",
        "-movie_count",
        "name",
        "pk",
    )[:3]

    # Latest visitor reviews
    latest_reviews = Review.objects.filter(
        movie__in=available_movies,
    ).select_related(
        "movie",
        "user",
        "user__profile",
    ).order_by(
        "-created_at",
        "-pk",
    )[:6]

    # Website statistics
    stats = {
        "total_movies": available_movies.count(),
        "total_actors": Actor.objects.count(),
        "total_reviews": Review.objects.filter(
            movie__in=available_movies,
        ).count(),
        "total_awards": Award.objects.filter(
            result=Award.Result.WON,
        ).count(),
    }

    context = {
        "featured_movie": featured_movie,
        "top_movies": top_movies,
        "recent_movies": recent_movies,
        "top_actors": top_actors,
        "latest_reviews": latest_reviews,
        "stats": stats,
    }

    return render(
        request,
        "core/home.html",
        context,
    )