from rest_framework import serializers
from bids.models import Bid
from django.db import transaction

from notifications.models import Notification


class BidSerializer(serializers.ModelSerializer):
    class Meta:
        model = Bid
        fields = ["id", "auction", "amount", "created_at"]

    def validate(self, data):
        auction = data["auction"]
        amount = data["amount"]
        user = self.context["request"].user

        if not auction.has_started():
            raise serializers.ValidationError("Auction has not started yet.")

        if auction.has_ended() or not auction.is_active:
            raise serializers.ValidationError("Auction has ended.")

        if auction.seller == user:
            raise serializers.ValidationError(
                "You cannot bid on your own auction."
            )

        min_required = auction.current_price + auction.min_increment
        if amount < min_required:
            raise serializers.ValidationError(
                f"Minimum next bid is {min_required}."
            )

        return data



    def create(self, validated_data):
        with transaction.atomic():
            auction = validated_data["auction"]

            # previous highest bidder
            previous_bid = auction.bids.order_by("-amount").first()

            bid = super().create(validated_data)

            auction.current_price = bid.amount
            auction.save(update_fields=["current_price"])

            # notify previous bidder
            if previous_bid and previous_bid.bidder != bid.bidder:
                Notification.objects.create(
                    user=previous_bid.bidder,
                    message=f"You were outbid on auction for {auction.bike.title}"
                )

        return bid
