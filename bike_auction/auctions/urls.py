from django.urls import path
from .views import home_view, auction_detail_view, create_auction_view, dashboard_view

urlpatterns = [
    path("", home_view, name="home"),
    path("auctions/<int:pk>/", auction_detail_view, name="auction-detail"),
    path("dashboard/", dashboard_view, name="dashboard"),
    path("auctions/create/", create_auction_view, name="create-auction"),
]
