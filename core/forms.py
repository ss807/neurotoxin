from django import forms
from .models import Booking, PatientDocument
from django.utils import timezone
import datetime

class BookingForm(forms.ModelForm):
    contact_input = forms.CharField(required=True)
    mode = forms.CharField(required=True)
    service = forms.CharField(required=True)
    
    # Hidden fields from the dynamic slot list
    availability_id = forms.UUIDField(required=True)
    start_time = forms.DateTimeField(required=True) # ISO format expected

    class Meta:
        model = Booking
        fields = ['start_time']

    def save(self, commit=True):
        instance = super().save(commit=False)
        
        # 1. Handle Privacy Mode & Contact Info
        mode = self.cleaned_data.get('mode')
        contact = self.cleaned_data.get('contact_input')
        
        if mode == 'ghost':
            instance.privacy_mode = Booking.PrivacyMode.GHOST
            instance.display_name = contact
            instance.phone_hash = None 
        else:
            instance.privacy_mode = Booking.PrivacyMode.VERIFIED
            instance.phone_hash = contact 
            instance.display_name = "Verified Patient" # Or parse from contact if needed

        # 2. Handle Service, Session Type, Availability
        service_val = self.cleaned_data.get('service')
        
        if service_val == '500':
            instance.session_type = Booking.SessionType.FULL
            duration = 50
        elif service_val == '49':
            instance.session_type = Booking.SessionType.SHORT_PRIORITY
            duration = 15
        else:
            instance.session_type = Booking.SessionType.SHORT_FREE
            duration = 15
            
        instance.availability_id = self.cleaned_data.get('availability_id')
        instance.start_time = self.cleaned_data.get('start_time')
        instance.end_time = instance.start_time + datetime.timedelta(minutes=duration)

        if commit:
            instance.save()
        return instance

class DocumentUploadForm(forms.ModelForm):
    class Meta:
        model = PatientDocument
        fields = ['file']
