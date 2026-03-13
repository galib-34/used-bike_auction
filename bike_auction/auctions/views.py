from datetime import timedelta
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render, redirect

from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework import status

from auctions.models import Auction
from auctions.serializers import AuctionSerializer
from bids.serializers import BidSerializer
from accounts.models import Bike

@login_required
def dashboard_view(request):
    user = request.user

    my_auctions = Auction.objects.filter(seller=user).order_by("-start_time")
    won_auctions = Auction.objects.filter(winner=user)

    my_bikes = Bike.objects.filter(owner=user)

    return render(
        request,
        "dashboard.html",
        {
            "my_auctions": my_auctions,
            "won_auctions": won_auctions,
            "my_bikes": my_bikes,
        }
    )


@login_required
def create_auction_view(request):
    error = None
    bikes = Bike.objects.filter(owner=request.user)

    selected_bike_id = request.GET.get("bike")

    if request.method == "POST":
        bike_id = request.POST.get("bike")
        start_price = request.POST.get("start_price")
        duration_days = request.POST.get("duration_days")

        if not bike_id or not start_price or not duration_days:
            error = "All fields are required."
        else:
            bike = Bike.objects.filter(id=bike_id, owner=request.user).first()
            if not bike:
                error = "Invalid bike."
            else:
                start_time = timezone.now()
                end_time = start_time + timedelta(days=int(duration_days))

                Auction.objects.create(
                    bike=bike,
                    seller=request.user,
                    start_price=start_price,
                    current_price=start_price,
                    start_time=start_time,
                    end_time=end_time,
                )
                return redirect("dashboard")

    return render(
        request,
        "create_auction.html",
        {
            "bikes": bikes,
            "error": error,
            "selected_bike_id": selected_bike_id,
        }
    )

def home_view(request):
    auctions = Auction.objects.all()
    for auction in auctions:
        auction.auto_close_if_ended()

    return render(request, "home.html", {"auctions": auctions})


@login_required
def auction_detail_view(request, pk):
    auction = get_object_or_404(Auction, pk=pk)
    auction.auto_close_if_ended()

    errors = None

    if request.method == "POST":
        serializer = BidSerializer(
            data={
                "auction": auction.id,
                "amount": request.POST.get("amount"),
            },
            context={"request": request},
        )

        if serializer.is_valid():
            serializer.save(bidder=request.user)
            return redirect("auction-detail", pk=auction.id)
        else:
            errors = serializer.errors

    bids = auction.bids.order_by("-amount")

    return render(
        request,
        "auction_detail.html",
        {
            "auction": auction,
            "bids": bids,
            "errors": errors,
        },
    )


# =========================
# API VIEWS
# =========================

class AuctionListCreateView(APIView):
    def get_permissions(self):
        if self.request.method == "POST":
            return [IsAuthenticated()]
        return [AllowAny()]

    def get(self, request):
        auctions = Auction.objects.all()
        for auction in auctions:
            auction.auto_close_if_ended()

        status_filter = request.query_params.get("status")

        if status_filter == "LIVE":
            auctions = auctions.filter(is_active=True)
        elif status_filter == "ENDED":
            auctions = auctions.filter(is_active=False)
        elif status_filter == "UPCOMING":
            auctions = auctions.filter(start_time__gt=timezone.now())

        serializer = AuctionSerializer(
            auctions.order_by("-start_time"),
            many=True,
            context={"request": request},
        )
        return Response(serializer.data)

    def post(self, request):
        bike_id = request.data.get("bike")

        if not bike_id:
            return Response(
                {"detail": "Bike is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        bike = get_object_or_404(Bike, id=bike_id)

        if bike.owner != request.user:
            return Response(
                {"detail": "You are not the owner of this bike."},
                status=status.HTTP_403_FORBIDDEN,
            )

        serializer = AuctionSerializer(
            data=request.data,
            context={"request": request},
        )

        if serializer.is_valid():
            serializer.save(
                seller=request.user,
                current_price=serializer.validated_data["start_price"],
            )
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class AuctionDetailView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, pk):
        auction = get_object_or_404(Auction, pk=pk)
        auction.auto_close_if_ended()

        serializer = AuctionSerializer(
            auction,
            context={"request": request},
        )
        return Response(serializer.data)