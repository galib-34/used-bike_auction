from django.urls import path
from .views import BidCreateView, AuctionBidsListView

urlpatterns = [
    
    path("", BidCreateView.as_view(), name="bid-create"),

    path(
        "auction/<int:auction_id>/",
        AuctionBidsListView.as_view(),
        name="auction-bids"
    ),
]
