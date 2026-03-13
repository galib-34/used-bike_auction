from django.conf import settings
from django.db import models
from django.utils import timezone
from accounts.models import Bike
from notifications.models import Notification

User = settings.AUTH_USER_MODEL


class MechanicProfile(models.Model):
    name = models.CharField(max_length=120)
    city = models.CharField(max_length=120)
    specialization = models.CharField(max_length=200, blank=True)

    total_references = models.PositiveIntegerField(default=0)
    upvotes = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ('name', 'city')

    def __str__(self):
        return f"{self.name} - {self.city}"


class ServiceRecord(models.Model):
    bike = models.ForeignKey(
        Bike,
        on_delete=models.CASCADE,
        related_name='service_records'
    )
    mechanic = models.ForeignKey(
        MechanicProfile,
        on_delete=models.PROTECT
    )
    description = models.TextField()
    service_date = models.DateField()
    receipt = models.ImageField(upload_to='receipts/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
class Auction(models.Model):
    min_increment = models.DecimalField(
    max_digits=10,
    decimal_places=2,
    default=500
    )

    bike = models.OneToOneField(
        Bike,
        on_delete=models.CASCADE,
        related_name="auction"
    )
    seller = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="auctions"
    )

    start_price = models.DecimalField(max_digits=10, decimal_places=2)
    current_price = models.DecimalField(max_digits=10, decimal_places=2)

    start_time = models.DateTimeField(default=timezone.now)
    end_time = models.DateTimeField()

    is_active = models.BooleanField(default=True)

    winner = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="won_auctions"
    )

    def has_started(self):
        return timezone.now() >= self.start_time

    def has_ended(self):
        return timezone.now() >= self.end_time and self.is_active


    def auto_close_if_ended(self):
        if self.is_active and self.has_ended():
            self.is_active = False
            self.save(update_fields=["is_active"])
            self.select_winner()


    def select_winner(self):
        if self.winner is not None:
            return self.winner

        highest_bid = self.bids.order_by("-amount").first()
        if highest_bid:
            self.winner = highest_bid.bidder
            self.save(update_fields=["winner"])

            Notification.objects.create(
                user=self.winner,
                message=f"You won the auction for {self.bike.title}"
            )

        return self.winner

    def get_status(self):
        now = timezone.now()

        if now < self.start_time:
            return "UPCOMING"
        if self.is_active and self.start_time <= now < self.end_time:
            return "LIVE"
        return "ENDED"

    def __str__(self):
        return f"Auction for {self.bike.title}"
