import uuid
from django.db import models
from django.contrib.auth.models import User

from django.core.exceptions import ValidationError

class PatientProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone_number = models.CharField(max_length=15, unique=True, null=True, blank=True)
    is_phone_verified = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username}'s Profile"

class Availability(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    
    # Exhaustive flags for allowed session types
    allow_short_priority = models.BooleanField(default=True, verbose_name="Allow Short (Priority)")
    allow_short_free = models.BooleanField(default=False, verbose_name="Allow Short (Free)")
    allow_full = models.BooleanField(default=False, verbose_name="Allow Full Session")
    
    is_booked = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def clean(self):
        super().clean()
        if self.start_time and self.end_time:
            duration = (self.end_time - self.start_time).total_seconds() / 60
            
            if self.allow_full and duration < 50:
                raise ValidationError("Slot must be at least 50 minutes long to allow Full Sessions.")
            
            if (self.allow_short_priority or self.allow_short_free) and duration < 15:
                raise ValidationError("Slot must be at least 15 minutes long to allow Short Sessions.")
                
            if self.allow_short_priority and self.allow_short_free:
                raise ValidationError("Slot cannot be both Priority and Free used for Short Sessions simultaneously.")

            # Check for overlaps
            overlapping_slots = Availability.objects.filter(
                start_time__lt=self.end_time,
                end_time__gt=self.start_time
            )
            if self.pk:
                overlapping_slots = overlapping_slots.exclude(pk=self.pk)
            
            if overlapping_slots.exists():
                 raise ValidationError("This time slot overlaps with an existing availability.")

    def save(self, *args, **kwargs):
        self.full_clean() # Enforce validation on save
        super().save(*args, **kwargs)

    def __str__(self):
        types = []
        if self.allow_short_priority: types.append("Short(P)")
        if self.allow_short_free: types.append("Short(F)")
        if self.allow_full: types.append("Full")
        return f"{self.start_time.strftime('%Y-%m-%d %H:%M')} [{', '.join(types)}]"

class Booking(models.Model):
    class PrivacyMode(models.TextChoices):
        GHOST = 'GHOST', 'Ghost'
        VERIFIED = 'VERIFIED', 'Verified'

    class SessionType(models.TextChoices):
        SHORT_PRIORITY = 'SHORT_PRIORITY', 'Short Session (Priority)'
        SHORT_FREE = 'SHORT_FREE', 'Short Session (Free)'
        FULL = 'FULL', 'Full Session'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Link to Availability (Many Bookings can belong to one Availability Window)
    availability = models.ForeignKey(Availability, on_delete=models.SET_NULL, null=True, blank=True, related_name='bookings')
    
    # Specific timing of this booking
    start_time = models.DateTimeField(null=True)
    end_time = models.DateTimeField(null=True)
    
    session_type = models.CharField(max_length=20, choices=SessionType.choices, default=SessionType.SHORT_PRIORITY)
    
    privacy_mode = models.CharField(max_length=10, choices=PrivacyMode.choices)
    display_name = models.CharField(max_length=50) # Pseudonym or Real Name
    phone_hash = models.CharField(max_length=128, null=True, blank=True)
    
    payment_status = models.BooleanField(default=False)
    
    # Clinical Data (Added post-booking)
    triage_score = models.IntegerField(null=True, blank=True)
    vitals_bp_systolic = models.IntegerField(null=True, blank=True)
    vitals_heart_rate = models.IntegerField(null=True, blank=True)

    # Razorpay Payment Details
    razorpay_order_id = models.CharField(max_length=100, null=True, blank=True)
    razorpay_payment_id = models.CharField(max_length=100, null=True, blank=True)
    razorpay_signature = models.CharField(max_length=200, null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.display_name} ({self.get_session_type_display()})"

from django.contrib.auth.models import User

class PatientDocument(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    # user can be null if we want to allow uploads before full account creation, 
    # but for dashboard we assume user exists.
    # We'll use 'patient' to link to User model.
    # Check if User model is custom or default. Using default for now as per imports.
    patient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='documents')
    title = models.CharField(max_length=255)
    file = models.FileField(upload_to='patient_documents/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.title} - {self.patient.username}"

class TestResult(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    patient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='test_results')
    test_name = models.CharField(max_length=100) # e.g., "PHQ-9", "GAD-7"
    score = models.IntegerField()
    interpretation = models.CharField(max_length=255, null=True, blank=True) # e.g. "Mild Anxiety"
    date_taken = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.test_name}: {self.score} ({self.date_taken.strftime('%Y-%m-%d')})"
