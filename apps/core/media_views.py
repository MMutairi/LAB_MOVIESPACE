from pathlib import PurePosixPath

from django.db.models import Q
from django.http import FileResponse, Http404
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

from apps.accounts.models import Profile
from apps.accounts.permissions import can_access_movie
from apps.actors.models import Actor
from apps.movies.models import Movie, MovieImage

IMAGE_TYPES = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".gif": "image/gif",
    ".avif": "image/avif",
}


def get_movie_file(request, path):

    is_admin = (
        request.user.is_authenticated
        and request.user.is_active
        and request.user.is_superuser
    )

    if path.startswith("movies/posters/"):

        movies = list(
            Movie.objects.filter(
                featured_image=path,
            )
        )

        if not movies:
            raise Http404()

        if not is_admin and not all(
            can_access_movie(request.user, movie)
            for movie in movies
        ):
            raise Http404()

        return movies[0].featured_image

    if path.startswith("movies/gallery/"):

        images = list(
            MovieImage.objects.filter(
                image=path,
            ).select_related("movie")
        )

        if not images:
            raise Http404()

        if not is_admin and not all(
            can_access_movie(
                request.user,
                image.movie,
            )
            for image in images
        ):
            raise Http404()

        return images[0].image

    raise Http404()


def get_profile_file(request, path):

    profiles = list(
        Profile.objects.filter(
            Q(avatar=path)
            | Q(cover_image=path)
        ).select_related("user")
    )

    if not profiles:
        raise Http404()

    for profile in profiles:

        is_owner = (
            request.user.is_authenticated
            and request.user.pk == profile.user_id
        )

        if not (
            is_owner
            or profile.can_show_public_profile
        ):
            raise Http404()

    profile = profiles[0]

    if profile.avatar.name == path:
        return profile.avatar

    return profile.cover_image


def get_actor_file(path):

    actor = Actor.objects.filter(
        avatar=path,
    ).first()

    if actor is None:
        raise Http404()

    return actor.avatar


@never_cache
@require_safe
def protected_media(request, path):

    if path.startswith("movies/"):

        file_field = get_movie_file(
            request,
            path,
        )

    elif path.startswith("users/"):

        file_field = get_profile_file(
            request,
            path,
        )

    elif path.startswith("actors/avatars/"):

        file_field = get_actor_file(path)

    else:

        raise Http404()

    extension = PurePosixPath(
        file_field.name
    ).suffix.lower()

    content_type = IMAGE_TYPES.get(extension)

    if content_type is None:
        raise Http404()

    try:

        file = file_field.storage.open(
            file_field.name,
            "rb",
        )

    except FileNotFoundError:

        raise Http404(
            "Image not found."
        )

    response = FileResponse(
        file,
        content_type=content_type,
    )

    response["X-Content-Type-Options"] = "nosniff"

    return response