from django.urls import path

from . import views


urlpatterns = [
    path("health/", views.customer_health, name="customer-health"),
    path("info/",views.customer_info,name="customer-info"),
]