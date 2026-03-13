from rest_framework import serializers
from auctions.models import Auction
from bids.models import Bid

class BidReadSerializer(serializers.ModelSerializer):
    bidder = serializers.StringRelatedField()

    class Meta:
        model = Bid
        fields = ["id", "bidder", "amount", "created_at"]



class AuctionSerializer(serializers.ModelSerializer):
    seller = serializers.ReadOnlyField(source="seller.username")
    winner = serializers.SerializerMethodField()
    status = serializers.SerializerMethodField()
    bids = BidReadSerializer(many=True, read_only=True)

    class Meta:
        model = Auction
        fields = "__all__"

    def get_winner(self, obj):
        # Hide winner until auction ends
        if obj.is_active:
            return None
        return obj.winner.username if obj.winner else None

    def get_status(self, obj):
        return obj.get_status()




class BidSerializer(serializers.ModelSerializer):
    class Meta:
        model = Bid
        fields = "__all__"

    def validate(self, data):
        auction = data["auction"]
        amount = data["amount"]

        if not auction.has_started():
            raise serializers.ValidationError("Auction has not started yet.")

        if auction.has_ended() or not auction.is_active:
            raise serializers.ValidationError("Auction has ended.")

        if amount <= auction.current_price:
            raise serializers.ValidationError(
                "Bid must be higher than current price."
            )

        return data

    def create(self, validated_data):
        bid = super().create(validated_data)

        auction = bid.auction
        auction.current_price = bid.amount
        auction.save()

        return bid
