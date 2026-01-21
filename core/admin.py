from django.contrib import admin
from .models import Booking, Availability

@admin.register(Availability)
class AvailabilityAdmin(admin.ModelAdmin):
    list_display = ('start_time', 'end_time', 'allowed_types_display', 'is_booked')
    list_filter = ('allow_short_priority', 'allow_short_free', 'allow_full', 'is_booked', 'start_time')
    date_hierarchy = 'start_time'
    ordering = ('-start_time',)
    
    def allowed_types_display(self, obj):
        types = []
        if obj.allow_short_priority: types.append("Short(P)")
        if obj.allow_short_free: types.append("Short(F)")
        if obj.allow_full: types.append("Full")
        return ", ".join(types) or "None"
    allowed_types_display.short_description = "Allowed Sessions"

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('display_name', 'privacy_mode', 'session_type', 'payment_status', 'created_at')
    list_filter = ('session_type', 'privacy_mode', 'payment_status', 'created_at')
    search_fields = ('display_name', 'phone_hash')
