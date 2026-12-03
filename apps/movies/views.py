from django.core.paginator import Paginator
from django.db.models import Avg, Count, Exists, F, OuterRef, Q
from django.shortcuts import render
from django.views.decorators.http import require_GET

from .models import Category, Movie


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