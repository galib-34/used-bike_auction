from django.db import models
from django.contrib.auth.models import User


class Bike(models.Model):
    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="owned_bikes"
    )
    title = models.CharField(
        max_length=100
    )
    description = models.TextField(
        blank=True
    )
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )
    is_available = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    
    )
    is_deleted = models.BooleanField(default=False)  
    
    def __str__(self):
        return f"{self.title} (₹{self.price})"