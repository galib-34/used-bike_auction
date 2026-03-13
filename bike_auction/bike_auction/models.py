from django.db import models
from django.contrib.auth.models import User

class Bike(models.Model):
    seller = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="auction_bikes"   # ✅ different
    )
    start_price = models.DecimalField(max_digits=10, decimal_places=2)
