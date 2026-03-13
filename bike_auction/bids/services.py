from django.db import transaction
from django.core.exceptions import ValidationError
from auctions.models import Auction
from .models import Bid


@transaction.atomic
def place_bid(user, auction_id, amount):
    auction = Auction.objects.select_for_update().get(id=auction_id)

    if auction.bike.seller_id == user.id:
        raise ValidationError("You cannot bid on your own auction.")

    highest_bid = auction.bids.first()

    if highest_bid and amount <= highest_bid.amount:
        raise ValidationError("Bid must be higher than current highest bid.")

    return Bid.objects.create(
        auction=auction,
        bidder=user,
        amount=amount
    )
