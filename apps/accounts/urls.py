from django.urls import path

from . import views

app_name = "accounts"

urlpatterns = [

    path(
        "register/",
        views.register,
        name="register",
    ),

    path(
        "login/",
        views.UserLoginView.as_view(),
        name="login",
    ),

    path(
        "logout/",
        views.UserLogoutView.as_view(),
        name="logout",
    ),

    path(
        "profile/",
        views.my_profile,
        name="my_profile",
    ),

    path(
        "profile/edit/",
        views.edit_profile,
        name="edit_profile",
    ),

    path(
        "users/<int:pk>/",
        views.user_profile,
        name="user_profile",
    ),

    path(
        "password/change/",
        views.UserPasswordChangeView.as_view(),
        name="change_password",
    ),

]