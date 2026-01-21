from rest_framework import serializers
from .models import Availability, Booking

class AvailabilitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Availability
        fields = '__all__'

class BookingSerializer(serializers.ModelSerializer):
    availability = AvailabilitySerializer(read_only=True)
    availability_id = serializers.PrimaryKeyRelatedField(
        queryset=Availability.objects.all(), 
        source='availability', 
        write_only=True,
        allow_null=True,
        required=False
    )

    class Meta:
        model = Booking
        fields = '__all__'
