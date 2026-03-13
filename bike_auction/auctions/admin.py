from django.contrib import admin
from .models import Bike, Auction, MechanicProfile, ServiceRecord

admin.site.register(Bike)
admin.site.register(Auction)
admin.site.register(MechanicProfile)
admin.site.register(ServiceRecord)
