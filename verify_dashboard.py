
import os
import django
from django.utils import timezone
from datetime import timedelta
from django.core.files.base import ContentFile

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'neurotonin.settings')
django.setup()

from django.contrib.auth.models import User
from core.models import Booking, PatientDocument, TestResult, Availability 

def create_verification_data():
    # 1. Create or Get User
    user, created = User.objects.get_or_create(username='testpatient', defaults={'first_name': 'Rahul', 'email': 'rahul@example.com'})
    if created:
        user.set_password('password123')
        user.save()
        print(f"Created user: {user.username}")
    else:
        print(f"Using existing user: {user.username}")

    # 2. Create Future Booking
    now = timezone.now()
    
    # Ensure availability exists
    av, _ = Availability.objects.get_or_create(
        start_time=now.replace(hour=10, minute=0, second=0, microsecond=0) + timedelta(days=1),
        end_time=now.replace(hour=18, minute=0, second=0, microsecond=0) + timedelta(days=1),
        defaults={'allow_short_priority': True}
    )

    future_booking, _ = Booking.objects.get_or_create(
        display_name=user.first_name,
        defaults={
            'start_time': now + timedelta(hours=2),
            'end_time': now + timedelta(hours=2, minutes=30),
            'session_type': 'SHORT_PRIORITY',
            'privacy_mode': 'VERIFIED',
            'payment_status': False,
            'availability': av
        }
    )
    print(f"Created future booking: {future_booking}")

    # 3. Create Past Booking
    past_booking, _ = Booking.objects.get_or_create(
        display_name=user.first_name,
        start_time=now - timedelta(days=5),
        defaults={
            'end_time': now - timedelta(days=5, minutes=30),
            'session_type': 'FULL',
            'privacy_mode': 'VERIFIED',
            'payment_status': True,
             'availability': av
        }
    )
    print(f"Created past booking: {past_booking}")

    # 4. Create Document
    doc, _ = PatientDocument.objects.get_or_create(
        patient=user,
        title="Blood Work - Jan 2026",
        defaults={
            'file': ContentFile(b"dummy content", name="bloodwork.pdf")
        }
    )
    print(f"Created document: {doc}")
    
    # 5. Create Test Result
    test, _ = TestResult.objects.get_or_create(
        patient=user,
        test_name="PHQ-9",
        defaults={
            'score': 12,
            'interpretation': "Moderate Depression"
        }
    )
    print(f"Created test result: {test}")

    print("\nData setup complete. You can login as 'testpatient' / 'password123'")

if __name__ == "__main__":
    create_verification_data()
