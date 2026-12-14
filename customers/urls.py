from django.urls import path
from . import views

urlpatterns = [

    path(
        "",
        views.CustomerListCreateAPIView.as_view(),
        name="customer-list-create"
    ),

    path(
        "<int:pk>/",
        views.CustomerDetailAPIView.as_view(),
        name="customer-detail"
    ),

    path(
        "orders/",
        views.OrderListAPIView.as_view(),
        name="order-list"
    ),
]