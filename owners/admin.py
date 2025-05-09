from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import VenueOwner, Venue, Booking
from users.models import *

# CUSTOM ADMIN FOR VENUE OWNER
@admin.register(VenueOwner)
class VenueOwnerAdmin(admin.ModelAdmin):
    list_display = ('user', 'mobile', 'type', 'status')
    list_filter = ('status', 'type')
    search_fields = ('user__username', 'mobile')
    list_editable = ('status',)

    # Optional: Custom admin action to bulk approve
    actions = ['approve_selected', 'reject_selected']

    def approve_selected(self, request, queryset):
        queryset.update(status='Approved')
        self.message_user(request, "Selected owners marked as approved.")
    approve_selected.short_description = "Approve selected owners"

    def reject_selected(self, request, queryset):
        queryset.update(status='Rejected')
        self.message_user(request, "Selected owners marked as rejected.")
    reject_selected.short_description = "Reject selected owners"

# CUSTOM ADMIN FOR VENUE
@admin.register(Venue)
class VenueAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner', 'city', 'price_per_hour', 'venue_status')
    list_filter = ('venue_type', 'city', 'venue_status')
    search_fields = ('name', 'city', 'owner__user__username')