from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from .models import Bid
from .serializers import BidSerializer
from auctions.models import Auction


class BidCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        auction_id = request.data.get("auction")
        amount = request.data.get("amount")

        if not auction_id or not amount:
            return Response(
                {"detail": "Auction and amount are required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            auction = Auction.objects.get(id=auction_id)
            auction.auto_close_if_ended()

        except Auction.DoesNotExist:
            return Response(
                {"detail": "Auction not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        if not auction.is_active:
            return Response(
                {"detail": "Auction is not active."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if auction.seller == request.user:
            return Response(
                {"detail": "You cannot bid on your own auction."},
                status=status.HTTP_403_FORBIDDEN
            )

        if float(amount) <= float(auction.current_price):
            return Response(
                {"detail": "Bid must be higher than current price."},
                status=status.HTTP_400_BAD_REQUEST
            )

        bid = Bid.objects.create(
            auction=auction,
            bidder=request.user,
            amount=amount
        )

        auction.current_price = amount
        auction.save()

        serializer = BidSerializer(bid)
        return Response(serializer.data, status=status.HTTP_201_CREATED)




from django.shortcuts import get_object_or_404

from .models import Bid
from .serializers import BidSerializer
from auctions.models import Auction


class AuctionBidsListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, auction_id):
        auction = get_object_or_404(Auction, id=auction_id)

        bids = auction.bids.order_by("-amount")
        serializer = BidSerializer(bids, many=True)

        return Response({
            "auction": auction.id,
            "bike": auction.bike.title,
            "current_price": auction.current_price,
            "total_bids": bids.count(),
            "bids": serializer.data
        })

class PlaceBidAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = BidSerializer(
            data=request.data,
            context={"request": request}
        )

        if serializer.is_valid():
            bid = serializer.save(bidder=request.user)
            return Response(
                BidSerializer(bid).data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )