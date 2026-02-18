"""URL patterns for accounts app."""

from django.urls import path

from . import views

urlpatterns = [
    # Task 1
    path("signup/", views.SignupView.as_view(), name="signup"),
    path("verify-otp/", views.VerifyOTPView.as_view(), name="verify-otp"),
    path("users/", views.UserListView.as_view(), name="user-list"),
    # Task 2
    path("login/", views.LoginView.as_view(), name="login"),
    # Task 3
    path("update/", views.UserUpdateView.as_view(), name="user-update"),
    # Task 4
    path("nearby/", views.NearbyUsersView.as_view(), name="nearby-users"),
]
