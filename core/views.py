from django.shortcuts import render, redirect
from django.views.decorators.http import require_http_methods
from django.http import HttpResponse
from .models import Booking, PatientDocument, TestResult
from .forms import BookingForm, DocumentUploadForm
from datetime import datetime, timedelta
from django.utils import timezone
from django.contrib.admin.views.decorators import staff_member_required
from django.conf import settings
from django.http import JsonResponse
import razorpay
import json

client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

def login_view(request):
    if request.user.is_authenticated:
        if request.user.is_staff or request.user.is_superuser:
            return redirect('dashboard')
        return redirect('patient_dashboard')
    return render(request, 'login.html')

@require_http_methods(["POST"])
def send_otp(request):
    phone = request.POST.get('phone_number')
    if not phone:
        return JsonResponse({'error': 'Phone number required'}, status=400)
    
    # In a real app, validate phone format here
    
    # Store OTP in session (Hardcoded for now)
    request.session['auth_otp'] = '123456'
    request.session['auth_phone'] = phone
    
    # Simulate sending...
    print(f"DEBUG: OTP for {phone} is 123456")
    
    return JsonResponse({'success': True, 'message': 'OTP sent'})

@require_http_methods(["POST"])
def verify_otp(request):
    entered_otp = request.POST.get('otp')
    phone = request.session.get('auth_phone')
    stored_otp = request.session.get('auth_otp')
    
    if not phone or not stored_otp:
         return JsonResponse({'error': 'Session expired. Request OTP again.'}, status=400)
         
    if entered_otp == '123456': # Hardcoded check as requested (ignoring stored_otp for safety in this task context if session cleared, but here stored_otp is set so we can compare or just check 123456)
        from django.contrib.auth.models import User
        from .models import PatientProfile
        from django.contrib.auth import login
        
        # Get or Create User
        # Using phone as username for simplicity
        user, created = User.objects.get_or_create(username=phone)
        if created:
            # Create profile
            PatientProfile.objects.create(user=user, phone_number=phone, is_phone_verified=True)
            # Set a dummy password or keep unusable
            user.set_unusable_password()
            user.save()
        
        # Log user in
        login(request, user, backend='django.contrib.auth.backends.ModelBackend')
        
        # Clear session
        del request.session['auth_otp']
        del request.session['auth_phone']
        
        return JsonResponse({'success': True, 'redirect_url': '/dashboard/' if user.is_staff else ('/auth/onboarding/' if created else '/dashboard/patient/')})
    else:
        return JsonResponse({'error': 'Invalid OTP'}, status=400)

@require_http_methods(["GET", "POST"])
def onboarding_view(request):
    if not request.user.is_authenticated:
        return redirect('login')
        
    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        
        user = request.user
        if full_name:
            # Simple splitting logic; for production consider more robust parsing
            parts = full_name.strip().split(' ', 1)
            user.first_name = parts[0]
            if len(parts) > 1:
                user.last_name = parts[1]
                
        if email:
            user.email = email
            
        user.save()
@require_http_methods(["GET", "POST"])
def onboarding_view(request):
    if not request.user.is_authenticated:
        return redirect('login')
        
    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        
        user = request.user
        if full_name:
            parts = full_name.strip().split(' ', 1)
            user.first_name = parts[0]
            if len(parts) > 1:
                user.last_name = parts[1]
                
        if email:
            user.email = email
            
        user.save()
        return redirect('patient_dashboard')
        
    return render(request, 'onboarding.html')

@require_http_methods(["GET", "POST"])
def settings_view(request):
    if not request.user.is_authenticated:
        return redirect('login')
    
    if request.method == 'POST':
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        
        user = request.user
        user.first_name = first_name
        user.last_name = last_name
        user.email = email
        user.save()
        
        # Add success message (optional, but good UX)
        # Using simple context variable for now or standard messages
        return render(request, 'settings.html', {
            'patient_profile': getattr(user, 'patient_profile', None),
            'success': True
        })

    return render(request, 'settings.html', {
        'patient_profile': getattr(request.user, 'patient_profile', None)
    })

@require_http_methods(["GET"]) # or POST if strictly sticking to REST, but GET is convenient for simple links
def logout_view(request):
    from django.contrib.auth import logout
    logout(request)
    return redirect('index')

def index(request):
    return render(request, 'index.html')

@staff_member_required
def admin_dashboard(request):
    from .models import PatientProfile, Booking
    
    # KPIs
    total_patients = PatientProfile.objects.count()
    today_appointments = Booking.objects.filter(start_time__date=datetime.now().date()).count()
    
    # Upcoming Bookings (Next 5)
    upcoming_appointments = Booking.objects.filter(
        start_time__gte=timezone.now()
    ).order_by('start_time')[:5]
    
    context = {
        'total_patients': total_patients,
        'today_appointments': today_appointments,
        'upcoming_appointments': upcoming_appointments,
        'user': request.user
    }
    return render(request, 'admin_dashboard.html', context)

@staff_member_required
def admin_patients_view(request):
    from .models import PatientProfile
    # Order by user join date desc for now
    patients = PatientProfile.objects.all().select_related('user').order_by('-user__date_joined')
    return render(request, 'admin_patients.html', {'patients': patients})

@staff_member_required
@require_http_methods(["GET", "POST"])
def admin_create_patient(request):
    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        phone = request.POST.get('phone_number')
        email = request.POST.get('email')
        
        # Validation
        from django.contrib.auth.models import User
        if User.objects.filter(username=phone).exists():
            return render(request, 'admin_create_patient.html', {'error': f'Patient with phone {phone} already exists.'})
        
        # Create User
        user = User.objects.create(username=phone)
        if full_name:
            parts = full_name.strip().split(' ', 1)
            user.first_name = parts[0]
            if len(parts) > 1:
                user.last_name = parts[1]
        
        if email:
            user.email = email
            
        user.set_unusable_password()
        user.save()
        
        # Create Profile
        from .models import PatientProfile
        PatientProfile.objects.create(user=user, phone_number=phone, is_phone_verified=True)
        
        return redirect('admin_patients')
        
        return redirect('admin_patients')
        
    return render(request, 'admin_create_patient.html')

@staff_member_required
def admin_calendar_view(request):
    from .models import Availability
    from datetime import datetime, timedelta
    
    today = datetime.now().date()
    today_str = today.strftime('%Y-%m-%d')
    error = None
    
    # POST: Create Availability
    if request.method == 'POST':
        date_str = request.POST.get('date')
        start_str = request.POST.get('start_time')
        end_str = request.POST.get('end_time')
        
        # Flags
        allow_priority = request.POST.get('allow_short_priority') == 'on'
        allow_free = request.POST.get('allow_short_free') == 'on'
        allow_full = request.POST.get('allow_full') == 'on'
        
        try:
            start_dt = datetime.strptime(f"{date_str} {start_str}", '%Y-%m-%d %H:%M')
            end_dt = datetime.strptime(f"{date_str} {end_str}", '%Y-%m-%d %H:%M')
            
            # Create
            Availability.objects.create(
                start_time=start_dt,
                end_time=end_dt,
                allow_short_priority=allow_priority,
                allow_short_free=allow_free,
                allow_full=allow_full
            )
            return redirect('admin_calendar')
        except Exception as e:
            error = str(e)

    # GET: Prepare Week Data
    days = []
    for i in range(7):
        curr_date = today + timedelta(days=i)
        
        # Fetch Availabilities for this specific day
        # Note: We use filter(start_time__date=curr_date)
        day_avs = Availability.objects.filter(start_time__date=curr_date).order_by('start_time').prefetch_related('bookings')
        
        days.append({
            'date': curr_date,
            'name': curr_date.strftime('%a'),
            'availabilities': day_avs
        })

    return render(request, 'admin_calendar.html', {
        'days': days,
        'today_str': today_str,
        'error': error
    })

@require_http_methods(["GET", "POST"])
def booking_view(request):
    # Common helper to generate dates
    # Default to TODAY
    today_str = datetime.now().strftime('%Y-%m-%d')
    selected_date_str = request.GET.get('date', today_str)
    
    # Generate next 5 days
    dates = []
    base_date = datetime.now().date()
    for i in range(0, 5): # Start from TODAY (0)
        curr_date = base_date + timedelta(days=i)
        dates.append({
            'obj': curr_date,
            'val': curr_date.strftime('%Y-%m-%d'),
            'day': curr_date.strftime('%a').upper(),
            'day_num': curr_date.strftime('%d'),
            'is_selected': curr_date.strftime('%Y-%m-%d') == selected_date_str
        })

    service = request.GET.get('service', '49')

    # Slot Generation Logic
    date_obj = datetime.strptime(selected_date_str, '%Y-%m-%d').date()
    # Fetch availabilities for the selected date
    availabilities = Availability.objects.filter(
        start_time__date=date_obj
    ).order_by('start_time')

    slots = []
    # Duration based on service type
    required_duration = 50 if service == '500' else 15
    
    # 48h Priority Logic
    # T+0 and T+1 are Priority Only
    cutoff_date = datetime.now().date() + timedelta(days=1)
    is_priority_window = date_obj <= cutoff_date

    # 60min Buffer Logic
    buffer_time = timezone.now() + timedelta(minutes=60)
    
    for av in availabilities:
        # Check if service allowed
        if service == '500':
            if not av.allow_full: continue
        
        elif service == '0': # Standard (Free)
            # BLOCK Standard if within Priority Window
            if is_priority_window: continue 
            if not av.allow_short_free: continue
            
        elif service == '49': # Priority (Paid)
            # If in Window, INCLUDE Free slots (Upgrade to Priority)
            if is_priority_window:
                if not (av.allow_short_priority or av.allow_short_free): continue
            else:
                if not av.allow_short_priority: continue

        # Generate potential slots
        current_time = av.start_time
        # Loop until fitting a slot would exceed end time
        while current_time + timedelta(minutes=required_duration) <= av.end_time:
            # Buffer Check (Must be > 60m from now)
            if current_time <= buffer_time:
                 current_time += timedelta(minutes=15)
                 continue

            slot_end = current_time + timedelta(minutes=required_duration)
            
            # Check overlap with existing bookings
            is_overlap = Booking.objects.filter(
                availability=av,
                start_time__lt=slot_end,
                end_time__gt=current_time
            ).exists()
            
            if not is_overlap:
                slots.append({
                    'time': current_time.strftime('%I:%M %p'),
                    'value': current_time.isoformat(),
                    'availability_id': av.id
                })
            
            # Step by 15 mins
            current_time += timedelta(minutes=15)

    # HTMX Partial for Slots: Return slots + updated calendar context
    if request.htmx and request.method == "GET":
        context = {
            'service': service,
            'dates': dates, 
            'selected_date': selected_date_str,
            'slots': slots,
            'is_priority_window': is_priority_window
        }
        return render(request, 'partials/slots.html', context)

    # Form Submission
    if request.method == "POST":
        form = BookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            
            # Payment Verification
            if booking.session_type == 'SHORT_PRIORITY' or request.POST.get('service') == '49':
                # Expect payment details
                razorpay_payment_id = request.POST.get('razorpay_payment_id')
                razorpay_order_id = request.POST.get('razorpay_order_id')
                razorpay_signature = request.POST.get('razorpay_signature')
                
                if razorpay_payment_id:
                     params_dict = {
                        'razorpay_order_id': razorpay_order_id,
                        'razorpay_payment_id': razorpay_payment_id,
                        'razorpay_signature': razorpay_signature
                     }
                     try:
                        client.utility.verify_payment_signature(params_dict)
                        booking.payment_status = True
                        booking.razorpay_payment_id = razorpay_payment_id
                        booking.razorpay_order_id = razorpay_order_id
                        booking.razorpay_signature = razorpay_signature
                     except razorpay.errors.SignatureVerificationError:
                        form.add_error(None, "Payment Verification Failed")
                        return render(request, 'booking.html', {
                            'service': request.POST.get('service', '49'),
                            'dates': dates,
                            'selected_date': selected_date_str,
                            'errors': form.errors
                        })
            
            booking.save()
            return render(request, 'booking_success.html', {'booking': booking})
        else:
            context = {
                'service': request.POST.get('service', '49'),
                'dates': dates, # Need dates for re-render
                'selected_date': selected_date_str,
                'errors': form.errors
            }
            return render(request, 'booking.html', context)

    # Initial Page Load
    context = {
        'service': service,
        'dates': dates,
        'selected_date': selected_date_str,
        'slots': slots,
        'is_priority_window': is_priority_window
    }
    return render(request, 'booking.html', context)

# API Views
@require_http_methods(["POST"])
def create_order(request):
    try:
        amount = 4900 # ₹49.00 in paise
        # Create Razorpay Order
        order_currency = 'INR'
        order_receipt = 'order_rcptid_11'
        
        data = {
            'amount': amount,
            'currency': order_currency,
            'receipt': order_receipt,
            'payment_capture': '1'
        }
        order = client.order.create(data=data)
        
        return JsonResponse({
            'id': order['id'],
            'amount': order['amount'],
            'currency': order['currency'],
            'keyId': settings.RAZORPAY_KEY_ID
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

from rest_framework import viewsets
from .serializers import AvailabilitySerializer, BookingSerializer
from .models import Availability

class AvailabilityViewSet(viewsets.ModelViewSet):
    queryset = Availability.objects.all().order_by('-start_time')
    serializer_class = AvailabilitySerializer

class BookingViewSet(viewsets.ModelViewSet):
    queryset = Booking.objects.all().order_by('-created_at')
    serializer_class = BookingSerializer

from django.contrib.auth.decorators import login_required
from .models import PatientDocument, TestResult

@login_required
def patient_dashboard(request):
    if request.method == 'POST':
        upload_form = DocumentUploadForm(request.POST, request.FILES)
        if upload_form.is_valid():
            doc = upload_form.save(commit=False)
            doc.patient = request.user
            # Use original filename as title if not specified (conceptually, though model has title field)
            # For this simple form we just let title be the filename if we don't have a title field in form.
            # But wait, we didn't add 'title' to form fields in forms.py, just 'file'.
            # So we must set title here.
            doc.title = doc.file.name
            doc.save()
            return redirect('patient_dashboard')
    else:
        upload_form = DocumentUploadForm()

    # Fetch upcoming booking (nearest future date)
    now = timezone.now()
    # Logic for finding "Upcoming" vs "Past"
    # We will just fetch all bookings for this user if we could, but we don't have user link yet.
    # We will stick to the previous implementation logic but fix the query if needed.
    # Since we can't filter by user easily without schema change, 
    # and previous code was just 'Booking.objects.filter(...)', 
    # we will keep distinct sets for demo.
    
    # NOTE: In a real app, we MUST filter by user. 
    # For this MVP without User FK on Booking, we just show global bookings (or filtered by session cookie if we had one).
    # We will proceed with the existing query structure.
    
    upcoming_booking = Booking.objects.filter(
        start_time__gt=now
    ).order_by('start_time').first()

    # Past bookings
    past_bookings = Booking.objects.filter(
        start_time__lt=now
    ).order_by('-start_time')[:5]

    # Documents
    documents = PatientDocument.objects.filter(patient=request.user).order_by('-uploaded_at')
    
    # Test Results (group by test_name and take latest)
    # Simple latest 5 for now
    test_results = TestResult.objects.filter(patient=request.user).order_by('-date_taken')[:5]

    return render(request, 'dashboard.html', {
        'upcoming_booking': upcoming_booking,
        'past_bookings': past_bookings,
        'documents': documents,
        'test_results': test_results,
        'user': request.user,
        'upload_form': upload_form
    })
