from rest_framework import serializers
from .models import Bike

class BikeSerializer(serializers.ModelSerializer):
    owner = serializers.ReadOnlyField(source="owner.username")

    class Meta:
        model = Bike
        fields = "__all__"
