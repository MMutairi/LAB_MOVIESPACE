from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import (
    LoginView,
    LogoutView,
    PasswordChangeView,
)
from django.db import transaction
from django.db.models import Avg, Count
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.cache import never_cache
from django.views.decorators.http import (
    require_GET,
    require_http_methods,
)

from apps.core.pagination import paginate_queryset
from apps.movies.querysets import with_movie_cards

from .forms import (
    LoginForm,
    ProfileUpdateForm,
    RegisterForm,
    UserUpdateForm,
    UserPasswordChangeForm,
)
from .models import Profile
from .permissions import get_allowed_age_ratings


@require_http_methods(["GET", "POST"])
def register(request):

    if request.user.is_authenticated:

        return redirect("core:home")

    if request.method == "POST":

        form = RegisterForm(request.POST)

        if form.is_valid():

            with transaction.atomic():

                user = form.save()

                profile, _ = Profile.objects.get_or_create(
                    user=user,
                )

                profile.date_of_birth = (
                    form.cleaned_data["date_of_birth"]
                )

                profile.save(
                    update_fields=[
                        "date_of_birth",
                        "updated_at",
                    ],
                )

            messages.success(
                request,
                "Your account was created successfully. "
                "You can now sign in.",
            )

            return redirect("accounts:login")

    else:

        form = RegisterForm()

    return render(
        request,
        "accounts/register.html",
        {"form": form},
    )
class UserLoginView(LoginView):

    template_name = "accounts/login.html"

    authentication_form = LoginForm

    redirect_authenticated_user = True

    def form_valid(self, form):

        response = super().form_valid(form)

        name = (
            self.request.user.first_name
            or self.request.user.username
        )

        messages.success(
            self.request,
            f"Welcome back, {name}!",
        )

        return response
class UserLogoutView(LogoutView):

    def post(self, request, *args, **kwargs):

        response = super().post(
            request,
            *args,
            **kwargs,
        )

        messages.info(
            request,
            "You have been logged out successfully.",
        )

        return response

def render_profile(request, profile):

    profile_user = profile.user

    is_owner = (
        request.user.is_authenticated
        and request.user.pk == profile_user.pk
    )

    if not is_owner:
        if not profile.can_show_public_profile:
            raise Http404(
                "Profile not available."
            )

    allowed_ratings = get_allowed_age_ratings(
        request.user
    )

    reviews = profile_user.reviews.filter(
        movie__age_rating__in=allowed_ratings
    ).select_related(
        "movie",
        "user",
        "user__profile",
    )

    favorite_movies = with_movie_cards(
        profile.favorite_movies.filter(
            age_rating__in=allowed_ratings,
        )
    )

    statistics = reviews.aggregate(
        total_reviews=Count("id"),
        movies_reviewed=Count(
            "movie",
            distinct=True,
        ),
        average_rating=Avg("score"),
    )

    favorite_page, _ = paginate_queryset(
        request,
        favorite_movies.order_by(
            "title",
            "pk",
        ),
        per_page=6,
        page_param="favorites_page",
    )

    statistics["total_favorites"] = (
        favorite_page.paginator.count
    )

    context = {
        "profile": profile,
        "profile_user": profile_user,
        "is_owner": is_owner,
        "statistics": statistics,
        "reviews": reviews[:6],
        "favorite_movies": favorite_page.object_list,
        "favorite_page": favorite_page,
        "favorite_genres": profile.favorite_genres.all(),
    }

    return render(
        request,
        "accounts/profile.html",
        context,
    )


@never_cache
@login_required
@require_GET
def my_profile(request):

    profile = get_object_or_404(
        Profile.objects.select_related("user"),
        user=request.user,
    )

    return render_profile(request, profile)


@never_cache
@require_GET
def user_profile(request, pk):

    profile = get_object_or_404(
        Profile.objects.select_related("user"),
        user_id=pk,
        user__is_active=True,
    )

    return render_profile(request, profile)


@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def edit_profile(request):

    profile = get_object_or_404(
        Profile,
        user=request.user,
    )

    if request.method == "POST":

        user_form = UserUpdateForm(
            request.POST,
            instance=request.user,
        )

        profile_form = ProfileUpdateForm(
            request.POST,
            request.FILES,
            instance=profile,
        )

        user_valid = user_form.is_valid()

        profile_valid = profile_form.is_valid()

        if user_valid and profile_valid:

            with transaction.atomic():

                user_form.save()

                profile_form.save()

            messages.success(
                request,
                "Your profile has been updated successfully.",
            )

            return redirect("accounts:my_profile")

        messages.error(
            request,
            "Please correct the errors below.",
        )

    else:

        user_form = UserUpdateForm(
            instance=request.user,
        )

        profile_form = ProfileUpdateForm(
            instance=profile,
        )

    context = {
        "user_form": user_form,
        "profile_form": profile_form,
        "profile": profile,
    }

    return render(
        request,
        "accounts/edit_profile.html",
        context,
    )


class UserPasswordChangeView(PasswordChangeView):
    template_name = "accounts/change_password.html"
    form_class = UserPasswordChangeForm
    success_url = reverse_lazy(
        "accounts:my_profile"
    )

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(
            self.request,
            "Your password has been changed successfully.",
        )
        return response