from django.contrib import messages
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from .forms import LoginForm, RegisterForm


@require_http_methods(["GET", "POST"])
def register(request):

    if request.user.is_authenticated:
        return redirect("core:home")

    if request.method == "POST":

        form = RegisterForm(request.POST)

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "Your account was created successfully. "
                "You can now sign in."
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
            f"Welcome back, {name}!"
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
            "You have been logged out successfully."
        )

        return response