"""
URL configuration for config project.
"""

from django.contrib import admin
from django.urls import path, include

from rest_framework_simplejwt.views import TokenRefreshView

from customers.views import (
    SecureTokenObtainPairView,
    LogoutAPIView,
)

urlpatterns = [
    path("admin/", admin.site.urls),

    path("api-auth/", include("rest_framework.urls")),

    path(
        "api/v1/customers/",
        include("customers.urls")
    ),

    path(
        "",
        include("customers.urls")
    ),

    # JWT Login
    # Protected by LoginRateThrottle
    path(
        "api/token/",
        SecureTokenObtainPairView.as_view(),
        name="token_obtain_pair",
    ),

    # Get new access token using refresh token
    path(
        "api/token/refresh/",
        TokenRefreshView.as_view(),
        name="token_refresh",
    ),

    path(
        "api/logout/",
        LogoutAPIView.as_view(),
        name="logout",
    ),
]