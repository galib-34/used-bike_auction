from django.urls import path
from .views import AuctionListCreateView, AuctionDetailView

urlpatterns = [
    path("", AuctionListCreateView.as_view(), name="auction-list"),
    path("<int:pk>/", AuctionDetailView.as_view(), name="auction-detail-api"),
]
