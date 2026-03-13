from django.core.exceptions import ValidationError
from .models import MechanicVote, MechanicProfile


def vote_mechanic(user, mechanic, seller):
    if seller.id == user.id:
        raise ValidationError("Sellers cannot vote on their own mechanic.")

    vote, created = MechanicVote.objects.get_or_create(
        mechanic=mechanic,
        voter=user
    )

    if not created:
        raise ValidationError("You already voted for this mechanic.")

    mechanic.upvotes += 1
    mechanic.save(update_fields=['upvotes'])

    return vote
