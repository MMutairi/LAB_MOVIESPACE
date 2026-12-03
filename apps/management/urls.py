from django.urls import path

from . import views

app_name = "management"

urlpatterns = [

    path(
        "",
        views.dashboard,
        name="dashboard",
    ),

    path(
        "movies/add/",
        views.movie_add,
        name="movie_add",
    ),

    path(
        "movies/<int:pk>/edit/",
        views.movie_edit,
        name="movie_edit",
    ),

    path(
        "movies/<int:pk>/delete/",
        views.movie_delete,
        name="movie_delete",
    ),

    path(
        "actors/add/",
        views.actor_add,
        name="actor_add",
    ),

    path(
        "actors/<int:pk>/edit/",
        views.actor_edit,
        name="actor_edit",
    ),

    path(
        "actors/<int:pk>/delete/",
        views.actor_delete,
        name="actor_delete",
    ),

    path(
        "awards/add/",
        views.award_add,
        name="award_add",
    ),

    path(
        "awards/<int:pk>/edit/",
        views.award_edit,
        name="award_edit",
    ),

    path(
        "awards/<int:pk>/delete/",
        views.award_delete,
        name="award_delete",
    ),

    path(
        "movies/<int:pk>/gallery/add/",
        views.gallery_add,
        name="gallery_add",
    ),

    path(
        "gallery/<int:pk>/delete/",
        views.gallery_delete,
        name="gallery_delete",
    ),

]