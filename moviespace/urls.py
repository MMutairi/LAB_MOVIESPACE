from django.urls import include, path

from apps.core.media_views import protected_media

urlpatterns = [

    path(
        "",
        include("apps.core.urls"),
    ),

    path(
        "movies/",
        include("apps.movies.urls"),
    ),

    path(
        "actors/",
        include("apps.actors.urls"),
    ),

    path(
        "manage/",
        include("apps.management.urls"),
    ),

    path(
        "accounts/",
        include("apps.accounts.urls"),
    ),

    path(
        "media/<path:path>",
        protected_media,
        name="protected_media",
    ),

]