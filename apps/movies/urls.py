from django.urls import path

from . import views

app_name = "movies"


urlpatterns = [

    path(
        "",
        views.movie_list,
        name="movie_list",
    ),

    path(
        "<int:pk>/",
        views.movie_detail,
        name="movie_detail",
    ),

    path(
        "<int:pk>/favorite/",
        views.update_favorite,
        name="update_favorite",
    ),
]