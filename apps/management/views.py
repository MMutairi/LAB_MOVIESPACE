from django.db import transaction
from django.db.models import Avg, Count, Exists, OuterRef, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string
from django.views.decorators.http import (
    require_GET,
    require_POST,
    require_http_methods,
)

from apps.movies.models import Movie, MovieImage, Review
from apps.movies.forms import (
    MovieForm,
    CastFormSet,
    MovieImageForm,
)

from apps.actors.models import Actor, Award
from apps.actors.forms import ActorForm, AwardForm


@require_GET
def dashboard(request):

    query = request.GET.get("q", "").strip()

    movies = Movie.objects.prefetch_related(
        "categories",
    ).annotate(
        average_score=Avg("reviews__score"),
        review_count=Count(
            "reviews",
            distinct=True,
        ),
        gallery_count=Count(
            "gallery_images",
            distinct=True,
        ),
    ).order_by("-release_year", "title")

    actors = Actor.objects.annotate(
        movie_count=Count(
            "movies",
            distinct=True,
        ),
        award_wins=Count(
            "awards",
            filter=Q(awards__result=Award.Result.WON),
            distinct=True,
        ),
        nomination_count=Count(
            "awards",
            distinct=True,
        ),
    ).order_by("-award_wins", "name")

    awards = Award.objects.select_related(
        "actor",
        "movie",
    ).order_by("-year", "award_name")

    if query:

        category_matches = Movie.categories.through.objects.filter(
            movie_id=OuterRef("pk"),
            category__name__icontains=query,
        )

        movies = movies.filter(
            Q(title__icontains=query)
            | Q(director__icontains=query)
            | Q(Exists(category_matches))
        )

        actors = actors.filter(
            Q(name__icontains=query)
            | Q(full_name__icontains=query)
            | Q(nationality__icontains=query)
        )

        awards = awards.filter(
            Q(award_name__icontains=query)
            | Q(actor__name__icontains=query)
            | Q(category__icontains=query)
            | Q(movie__title__icontains=query)
        )

    stats = {
        "total_movies": Movie.objects.count(),
        "total_actors": Actor.objects.count(),
        "total_reviews": Review.objects.count(),
        "total_awards": Award.objects.count(),
        "total_images": MovieImage.objects.count(),
    }

    context = {
        "movies": movies,
        "actors": actors,
        "awards": awards,
        "stats": stats,
        "query": query,
        "movie_table": {
            "records": movies,
            "singular": "movie",
            "plural": "movies",
            "icon": "bi-film",
            "add_url": "management:movie_add",
            "search_hint": "Try searching for another movie or director.",
        },
        "actor_table": {
            "records": actors,
            "singular": "actor",
            "plural": "actors",
            "icon": "bi-people-fill",
            "add_url": "management:actor_add",
            "search_hint": "Try searching for another name or nationality.",
        },
        "award_table": {
            "records": awards,
            "singular": "award",
            "plural": "awards",
            "icon": "bi-trophy-fill",
            "add_url": "management:award_add",
            "search_hint": "Try searching for another award, actor or movie.",
        },
    }

    if request.GET.get("partial") == "1":

        return JsonResponse({
            "success": True,

            "movies_html": render_to_string(
                "management/tables/movies_table.html",
                {
                    **context,
                    "table": context["movie_table"],
                },
                request=request,
            ),

            "actors_html": render_to_string(
                "management/tables/actors_table.html",
                {
                    **context,
                    "table": context["actor_table"],
                },
                request=request,
            ),

            "awards_html": render_to_string(
                "management/tables/awards_table.html",
                {
                    **context,
                    "table": context["award_table"],
                },
                request=request,
            ),

            "stats": stats,
        })

    return render(
        request,
        "management/dashboard.html",
        context,
    )


def success_response(message, **extra):

    return JsonResponse({
        "success": True,
        "message": message,
        **extra,
    })


def form_response(
    request,
    template,
    context,
    status=200,
):

    html = render_to_string(
        template,
        context,
        request=request,
    )

    return JsonResponse({
        "success": status < 400,
        "html": html,
    }, status=status)


def gallery_response(request, movie, message):

    gallery_images = movie.gallery_images.all()

    html = render_to_string(
        "management/modals/gallery_items.html",
        {
            "movie": movie,
            "gallery_images": gallery_images,
        },
        request=request,
    )

    return success_response(
        message,
        movie_id=movie.pk,
        image_count=len(gallery_images),
        gallery_html=html,
    )


def handle_movie_form(request, movie=None):

    is_edit = movie is not None

    if movie is None:
        movie = Movie()

    original_poster = movie.featured_image

    if request.method == "POST":

        form = MovieForm(
            request.POST,
            request.FILES,
            instance=movie,
        )

        cast_formset = CastFormSet(
            request.POST,
            instance=movie,
            prefix="cast",
        )

        form_valid = form.is_valid()
        cast_valid = cast_formset.is_valid()

        if form_valid and cast_valid:

            with transaction.atomic():

                saved_movie = form.save()

                cast_formset.instance = saved_movie
                cast_formset.save()

            message = (
                "Movie updated successfully."
                if is_edit
                else "Movie added successfully."
            )

            return success_response(
                message,
                movie_id=saved_movie.pk,
            )

        status = 400

    else:

        form = MovieForm(instance=movie)

        cast_formset = CastFormSet(
            instance=movie,
            prefix="cast",
        )

        status = 200

    gallery_images = (
        movie.gallery_images.all() # type: ignore
        if movie.pk
        else MovieImage.objects.none()
    )

    context = {
        "form": form,
        "cast_formset": cast_formset,
        "movie": movie,
        "is_edit": is_edit,
        "gallery_images": gallery_images,
        "gallery_form": MovieImageForm(),
        "original_poster": original_poster,
    }

    return form_response(
        request,
        "management/modals/movie_form.html",
        context,
        status=status,
    )


@require_http_methods(["GET", "POST"])
def movie_add(request):

    return handle_movie_form(request)


@require_http_methods(["GET", "POST"])
def movie_edit(request, pk):

    movie = get_object_or_404(
        Movie,
        pk=pk,
    )

    return handle_movie_form(
        request,
        movie,
    )


@require_POST
def movie_delete(request, pk):

    movie = get_object_or_404(
        Movie,
        pk=pk,
    )

    title = movie.title

    movie.delete()

    return success_response(
        f"{title} was deleted successfully."
    )


def handle_actor_form(request, actor=None):

    is_edit = actor is not None
    original_avatar = actor.avatar if actor else None

    if request.method == "POST":

        form = ActorForm(
            request.POST,
            request.FILES,
            instance=actor,
        )

        if form.is_valid():

            saved_actor = form.save()

            message = (
                "Actor updated successfully."
                if is_edit
                else "Actor added successfully."
            )

            return success_response(
                message,
                actor_id=saved_actor.pk,
            )

        status = 400

    else:

        form = ActorForm(instance=actor)

        status = 200

    context = {
        "form": form,
        "actor": actor,
        "is_edit": is_edit,
        "original_avatar": original_avatar,
    }

    return form_response(
        request,
        "management/modals/actor_form.html",
        context,
        status=status,
    )


@require_http_methods(["GET", "POST"])
def actor_add(request):

    return handle_actor_form(request)


@require_http_methods(["GET", "POST"])
def actor_edit(request, pk):

    actor = get_object_or_404(
        Actor,
        pk=pk,
    )

    return handle_actor_form(
        request,
        actor,
    )


@require_POST
def actor_delete(request, pk):

    actor = get_object_or_404(
        Actor,
        pk=pk,
    )

    name = actor.name

    actor.delete()

    return success_response(
        f"{name} was deleted successfully."
    )


def handle_award_form(request, award=None):

    is_edit = award is not None

    if request.method == "POST":

        form = AwardForm(
            request.POST,
            instance=award,
        )

        if form.is_valid():

            saved_award = form.save()

            message = (
                "Award updated successfully."
                if is_edit
                else "Award added successfully."
            )

            return success_response(
                message,
                award_id=saved_award.pk,
            )

        status = 400

    else:

        form = AwardForm(instance=award)

        status = 200

    context = {
        "form": form,
        "award": award,
        "is_edit": is_edit,
    }

    return form_response(
        request,
        "management/modals/award_form.html",
        context,
        status=status,
    )


@require_http_methods(["GET", "POST"])
def award_add(request):

    return handle_award_form(request)


@require_http_methods(["GET", "POST"])
def award_edit(request, pk):

    award = get_object_or_404(
        Award,
        pk=pk,
    )

    return handle_award_form(
        request,
        award,
    )

@require_POST
def award_delete(request, pk):

    award = get_object_or_404(
        Award,
        pk=pk,
    )

    name = award.award_name

    award.delete()

    return success_response(
        f"{name} was deleted successfully."
    )

@require_POST
def gallery_add(request, pk):

    movie = get_object_or_404(
        Movie,
        pk=pk,
    )

    images = request.FILES.getlist("images")

    if not images:

        return JsonResponse({
            "success": False,
            "message": "Please select at least one image.",
        }, status=400)

    valid_forms = []
    errors = []

    for image in images:

        form = MovieImageForm(
            data={},
            files={"image": image},
        )

        if form.is_valid():

            valid_forms.append(form)

        else:

            errors.append({
                "filename": image.name,
                "errors": form.errors.get_json_data(),
            })

    if errors:

        return JsonResponse({
            "success": False,
            "message": "One or more images are invalid.",
            "errors": errors,
        }, status=400)

    with transaction.atomic():

        for form in valid_forms:

            gallery_image = form.save(commit=False)

            gallery_image.movie = movie

            gallery_image.save()

    return gallery_response(
        request,
        movie,
        f"{len(valid_forms)} image(s) uploaded successfully.",
    )

@require_POST
def gallery_delete(request, pk):

    gallery_image = get_object_or_404(
        MovieImage,
        pk=pk,
    )

    movie = gallery_image.movie

    gallery_image.delete()

    return gallery_response(
        request,
        movie,
        "Gallery image deleted successfully.",
    )