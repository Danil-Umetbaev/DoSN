from django.urls import path, include
from .views import dashboard, profile_list, profile, OneNewsView, sign_up
from django.contrib.auth import views as auth_views
from django.views.generic.base import RedirectView

app_name = "dosn"

urlpatterns = [
    # path("", dashboard, name="dashboard"),
    #
    # path(
    #     'accounts/password_change/',
    #     auth_views.PasswordChangeView.as_view(
    #         template_name='registration/password_change_form.html',
    #         success_url='/accounts/password_change/done/'  # Явно указываем ваш URL
    #     ),
    #     name='password_change'
    # ),
    # path(
    #     'accounts/password_change/done/',
    #     auth_views.PasswordChangeDoneView.as_view(
    #         template_name='registration/password_change_done.html'
    #     ),
    #     name='password_change_done'
    # ),
    path("accounts/", include("django.contrib.auth.urls")),
    #
    # path("profile_list/", profile_list, name="profile_list"),
    # path("profile/<int:pk>", profile, name="profile"),
    # path("donews/<int:pk>", OneNewsView, name="don"),
    # path("sign_up/", sign_up, name="sign_up"),
    # path('', RedirectView.as_view(url='/accounts/login/', permanent=False)),

    path("", dashboard, name="dashboard"),
    path("profile_list/", profile_list, name="profile_list"),
    path("profile/<int:pk>", profile, name="profile"),
    path("donews/<int:pk>", OneNewsView, name="don"),
    path("sign_up/", sign_up, name="sign_up"),


]