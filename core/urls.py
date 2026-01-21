from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'availability', views.AvailabilityViewSet)
router.register(r'bookings', views.BookingViewSet)

urlpatterns = [
    path('', views.index, name='index'),
    path('booking/', views.booking_view, name='booking'),
    path('create-order/', views.create_order, name='create_order'),
    path('dashboard/', views.admin_dashboard, name='dashboard'),
    path('dashboard/patients/', views.admin_patients_view, name='admin_patients'),
    path('dashboard/patients/new/', views.admin_create_patient, name='admin_create_patient'),
    path('dashboard/calendar/', views.admin_calendar_view, name='admin_calendar'),
    path('dashboard/patient/', views.patient_dashboard, name='patient_dashboard'),
    path('auth/login/', views.login_view, name='login'),
    path('auth/send-otp/', views.send_otp, name='send_otp'),
    path('auth/verify-otp/', views.verify_otp, name='verify_otp'),
    path('auth/onboarding/', views.onboarding_view, name='onboarding'),
    path('auth/settings/', views.settings_view, name='settings'),
    path('auth/logout/', views.logout_view, name='logout'),
    path('api/', include(router.urls)),
]
