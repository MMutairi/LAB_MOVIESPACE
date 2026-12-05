from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Avg, Count, Exists, F, OuterRef, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_http_methods
from .forms import ReviewForm
from .models import Movie, Category
from .utils import get_trailer_data


@require_GET
def movie_list(request):

    # Get search and filter values

    query = request.GET.get("q", "").strip()

    selected_categories = request.GET.getlist("category")

    selected_age_rating = request.GET.get(
        "age_rating", ""
    )

    selected_year = request.GET.get("year", "")

    selected_sort = request.GET.get(
        "sort", "newest"
    )


    # Base queryset

    movies = Movie.objects.prefetch_related(
        "categories",
    ).annotate(
        average_score=Avg("reviews__score"),
        review_count=Count(
            "reviews",
            distinct=True,
        ),
    )


    # Search by title or director

    if query:

        movies = movies.filter(
            Q(title__icontains=query)
            | Q(director__icontains=query)
        )


    # Filter by multiple categories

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


    # Filter by age rating

    if selected_age_rating in Movie.AgeRating.values:

        movies = movies.filter(
            age_rating=selected_age_rating,
        )


    # Filter by release year

    if selected_year.isascii() and selected_year.isdigit():  # noqa: SIM102

        if len(selected_year) == 4:

            movies = movies.filter(
                release_year=int(selected_year),
            )


    # Movie sorting options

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


    # Apply sorting

    if selected_sort not in sorting_options:
        selected_sort = "newest"

    movies = movies.order_by(
        *sorting_options[selected_sort]
    )


    # Available categories

    categories = Category.objects.all()


    # Available release years

    release_years = Movie.objects.order_by(
        "-release_year",
    ).values_list(
        "release_year",
        flat=True,
    ).distinct()


    # Pagination

    paginator = Paginator(movies, 12)

    page_obj = paginator.get_page(
        request.GET.get("page")
    )

    page_range = paginator.get_elided_page_range(
        number=page_obj.number,
        on_each_side=1,
        on_ends=1,
    )


    # Template context

    context = {

        "movies": page_obj.object_list,

        "page_obj": page_obj,

        "page_range": page_range,

        "total_results": paginator.count,

        "total_movies": Movie.objects.count(),

        "categories": categories,

        "age_ratings": Movie.AgeRating.choices,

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


@require_http_methods(["GET", "POST"])
def movie_detail(request, pk):

    # Get movie information

    movie = get_object_or_404(
        Movie.objects.prefetch_related(
            "categories",
            "gallery_images",
            "cast_members__actor",
        ).annotate(
            average_score=Avg("reviews__score"),
            review_count=Count(
                "reviews",
                distinct=True,
            ),
        ),
        pk=pk,
    )

    # Review submission

    if request.method == "POST":

        review_form = ReviewForm(request.POST)

        if review_form.is_valid():

            review = review_form.save(
                commit=False,
            )

            review.movie = movie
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

    cast_members = movie.cast_members.select_related(
        "actor",
    )

    # Actor awards associated with this movie

    movie_awards = movie.actor_awards.select_related(
        "actor",
    ).order_by(
        "-year",
        "award_name",
        "pk",
    )

    gallery_images = movie.gallery_images.all()

    reviews = movie.reviews.all()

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

    category_ids = movie.categories.values_list(
        "pk",
        flat=True,
    )

    category_matches = (
        Movie.categories.through.objects.filter(
            movie_id=OuterRef("pk"),
            category_id__in=category_ids,
        )
    )

    related_movies = (
        Movie.objects
        .exclude(pk=movie.pk)
        .filter(Exists(category_matches))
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
        )[:4]
    )

    # Trailer information

    trailer = get_trailer_data(movie.trailer_url)

    # Template context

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
    }

    return render(
        request,
        "movies/movie_detail.html",
        context,
    )