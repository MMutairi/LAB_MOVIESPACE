from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import redirect_to_login
from django.db.models import (
    Count,
    Exists,
    F,
    OuterRef,
    Q,
    prefetch_related_objects,
)
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from apps.accounts.models import Profile
from apps.accounts.permissions import (
    can_access_movie,
    filter_movies_by_age,
    get_allowed_age_ratings,
)
from apps.core.pagination import paginate_queryset
from .forms import ReviewForm
from .models import Category, Movie
from .querysets import (
    with_movie_cards,
    with_movie_ratings,
)
from .utils import get_trailer_data


@never_cache
@require_GET
def movie_list(request):

    query = request.GET.get("q", "").strip()

    selected_categories = request.GET.getlist("category")

    selected_age_rating = request.GET.get(
        "age_rating", ""
    )

    selected_year = request.GET.get("year", "")

    selected_sort = request.GET.get(
        "sort", "newest"
    )


    available_movies = filter_movies_by_age(
        Movie.objects.all(),
        request.user,
    )

    movies = with_movie_cards(
        available_movies
    )


    filters = Q()

    if query:
        filters &= (
            Q(title__icontains=query)
            | Q(director__icontains=query)
        )

    if selected_categories:
        category_matches = (
            Movie.categories.through.objects.filter(
                movie_id=OuterRef("pk"),
                category__slug__in=selected_categories,
            )
        )

        movies = movies.filter(
            Exists(category_matches)
        )

    if selected_age_rating in Movie.AgeRating.values:
        filters &= Q(
            age_rating=selected_age_rating
        )

    if selected_year.isascii() and selected_year.isdigit():
        if len(selected_year) == 4:
            filters &= Q(
                release_year=int(selected_year)
            )

    movies = movies.filter(filters)


    sorting_options = {

        "newest": [
            "-release_year",
            "title",
            "pk",
        ],

        "oldest": [
            "release_year",
            "title",
            "pk",
        ],

        "rating": [
            F("average_score").desc(nulls_last=True),
            "-review_count",
            "title",
            "pk",
        ],

        "popular": [
            "-review_count",
            F("average_score").desc(nulls_last=True),
            "title",
            "pk",
        ],

        "title_asc": [
            "title",
            "pk",
        ],

        "title_desc": [
            "-title",
            "pk",
        ],

        "recently_added": [
            "-pk",
        ],

    }


    if selected_sort not in sorting_options:
        selected_sort = "newest"

    movies = movies.order_by(
        *sorting_options[selected_sort]
    )


    categories = Category.objects.all()

    release_years = available_movies.order_by(
        "-release_year",
    ).values_list(
        "release_year",
        flat=True,
    ).distinct()


    page_obj, page_range = paginate_queryset(
        request,
        movies,
        per_page=12,
    )


    context = {

        "movies": page_obj.object_list,

        "page_obj": page_obj,

        "page_range": page_range,

        "total_results": page_obj.paginator.count,

        "total_movies": available_movies.count(),

        "categories": categories,

        "age_ratings": [
            (value, label)
            for value, label in Movie.AgeRating.choices
            if value in get_allowed_age_ratings(
                request.user
            )
        ],

        "release_years": release_years,

        "query": query,

        "selected_categories": selected_categories,

        "selected_age_rating": selected_age_rating,

        "selected_year": selected_year,

        "selected_sort": selected_sort,

    }

    return render(
        request,
        "movies/movie_list.html",
        context,
    )


@never_cache
@require_http_methods(["GET", "POST"])
def movie_detail(request, pk):

    movie = get_object_or_404(
        with_movie_ratings(
            Movie.objects.all()
        ),
        pk=pk,
    )

    if not can_access_movie(request.user, movie):
        return render(
            request,
            "movies/age_restricted.html",
            status=403,
        )

    if request.method == "POST":

        if not request.user.is_authenticated:

            messages.warning(
                request,
                "Please log in to submit a review."
            )

            return redirect_to_login(
                request.path + "#reviews"
            )

        review_form = ReviewForm(request.POST)

        if review_form.is_valid():

            review = review_form.save(
                commit=False,
            )

            review.movie = movie
            review.user = request.user
            review.save()

            messages.success(
                request,
                "Your review has been submitted.",
            )

            return redirect(
                reverse(
                    "movies:movie_detail",
                    kwargs={"pk": movie.pk},
                )
                + "#reviews"
            )

        messages.error(
            request,
            "Please correct the errors in your review.",
        )

    else:

        review_form = ReviewForm()

    prefetch_related_objects(
        [movie],
        "categories",
        "gallery_images",
    )

    cast_members = movie.cast_members.select_related(
        "actor",
    )



    movie_awards = movie.actor_awards.select_related(
        "actor",
    ).order_by(
        "-year",
        "award_name",
        "pk",
    )

    gallery_images = movie.gallery_images.all()

    reviews = movie.reviews.select_related(
        "movie",
        "user",
        "user__profile",
    )

    rating_counts = dict(
        reviews.order_by()
        .values("score")
        .annotate(total=Count("pk"))
        .values_list("score", "total")
    )

    rating_distribution = []

    for score in range(5, 0, -1):

        count = rating_counts.get(score, 0)

        percentage = (
            count / movie.review_count * 100
            if movie.review_count
            else 0
        )

        rating_distribution.append({
            "score": score,
            "count": count,
            "percentage": round(percentage, 2),
        })

    category_ids = [
        category.pk
        for category in movie.categories.all()
    ]

    category_matches = (
        Movie.categories.through.objects.filter(
            movie_id=OuterRef("pk"),
            category_id__in=category_ids,
        )
    )

    related_movies = with_movie_cards(
        filter_movies_by_age(
            Movie.objects.all(),
            request.user,
        )
        .exclude(pk=movie.pk)
        .filter(Exists(category_matches))
    ).order_by(
        "-release_year",
        "title",
        "pk",
    )[:4]

    trailer = get_trailer_data(movie.trailer_url)

    is_favorite = False
    if request.user.is_authenticated:
        profile = getattr(
            request.user,
            "profile",
            None,
        )
        if profile is not None:
            is_favorite = (
                profile.favorite_movies.filter(
                    pk=movie.pk,
                ).exists()
            )

    context = {
        "movie": movie,
        "cast_members": cast_members,
        "gallery_images": gallery_images,
        "reviews": reviews,
        "review_form": review_form,
        "rating_distribution": rating_distribution,
        "related_movies": related_movies,
        "trailer": trailer,
        "movie_awards": movie_awards,
        "is_favorite": is_favorite,
    }

    return render(
        request,
        "movies/movie_detail.html",
        context,
    )


@login_required
@require_POST
def update_favorite(request, pk):
    movie = get_object_or_404(
        Movie,
        pk=pk,
    )
    profile = get_object_or_404(
        Profile,
        user=request.user,
    )
    action = request.POST.get("action")
    if action == "add":
        if not can_access_movie(
            request.user,
            movie,
        ):
            return render(
                request,
                "movies/age_restricted.html",
                status=403,
            )
        profile.favorite_movies.add(movie)
        messages.success(
            request,
            f"{movie.title} added to your favorites.",
        )
    elif action == "remove":
        profile.favorite_movies.remove(movie)
        messages.success(
            request,
            f"{movie.title} removed from your favorites.",
        )

    return redirect(
        "movies:movie_detail",
        pk=movie.pk,
    )