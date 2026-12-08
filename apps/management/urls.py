from django.urls import path

from apps.accounts.decorators import admin_required

from . import views

app_name = "management"

urlpatterns = [

    path(
        "",
        admin_required(views.dashboard),
        name="dashboard",
    ),

    path(
        "movies/add/",
        admin_required(views.movie_add),
        name="movie_add",
    ),

    path(
        "movies/<int:pk>/edit/",
        admin_required(views.movie_edit),
        name="movie_edit",
    ),

    path(
        "movies/<int:pk>/delete/",
        admin_required(views.movie_delete),
        name="movie_delete",
    ),

    path(
        "actors/add/",
        admin_required(views.actor_add),
        name="actor_add",
    ),

    path(
        "actors/<int:pk>/edit/",
        admin_required(views.actor_edit),
        name="actor_edit",
    ),

    path(
        "actors/<int:pk>/delete/",
        admin_required(views.actor_delete),
        name="actor_delete",
    ),

    path(
        "awards/add/",
        admin_required(views.award_add),
        name="award_add",
    ),

    path(
        "awards/<int:pk>/edit/",
        admin_required(views.award_edit),
        name="award_edit",
    ),

    path(
        "awards/<int:pk>/delete/",
        admin_required(views.award_delete),
        name="award_delete",
    ),

    path(
        "movies/<int:pk>/gallery/add/",
        admin_required(views.gallery_add),
        name="gallery_add",
    ),

    path(
        "gallery/<int:pk>/delete/",
        admin_required(views.gallery_delete),
        name="gallery_delete",
    ),

]