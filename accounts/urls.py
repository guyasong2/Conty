from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .views import (
    SignupView,
    UserLoginView,
    UserLogoutView,
    ProfileDetailView,
    ProfileUpdateView,
    SignupAPIView,
)

app_name = "accounts"

urlpatterns = [
    # HTML auth & profile
    path("signup/", SignupView.as_view(), name="signup"),
    path("login/", UserLoginView.as_view(), name="login"),
    path("logout/", UserLogoutView.as_view(), name="logout"),
    path("profile/", ProfileDetailView.as_view(), name="profile"),
    path("profile/edit/", ProfileUpdateView.as_view(), name="profile_edit"),

    # API JWT
    path("api/signup/", SignupAPIView.as_view(), name="api_signup"),
    path("api/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
]