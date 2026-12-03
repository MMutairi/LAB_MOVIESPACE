from django.db.models import Avg, Count, Q
from django.shortcuts import render
from django.views.decorators.http import require_GET

from apps.actors.models import Actor, Award
from apps.movies.models import Movie, Review


@require_GET
def home(request):

    # Base movies queryset
    movies = Movie.objects.prefetch_related(
        "categories",
    ).annotate(
        average_score=Avg("reviews__score"),
        review_count=Count(
            "reviews",
            distinct=True,
        ),
    )

    # Top 3 movies based on visitor ratings
    top_movies = movies.filter(
        review_count__gt=0,
    ).order_by(
        "-average_score",
        "-review_count",
        "-release_year",
        "title",
        "pk",
    )[:3]

    # Recently added movies
    recent_movies = movies.order_by(
        "-pk",
    )[:6]

    # Featured movie
    featured_movie = top_movies.first()

    # Fallback when no movies have reviews
    if featured_movie is None:

        featured_movie = recent_movies.first()

    # Top 3 actors based on awards won
    top_actors = Actor.objects.annotate(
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
        movie_count=Count(
            "movies",
            distinct=True,
        ),
    ).order_by(
        "-award_wins",
        "-nomination_count",
        "-movie_count",
        "name",
        "pk",
    )[:3]

    # Latest visitor reviews
    latest_reviews = Review.objects.select_related(
        "movie",
    ).order_by(
        "-created_at",
        "-pk",
    )[:6]

    # Website statistics
    stats = {
        "total_movies": Movie.objects.count(),
        "total_actors": Actor.objects.count(),
        "total_reviews": Review.objects.count(),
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