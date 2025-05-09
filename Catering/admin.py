from django.contrib import admin
from .models import (
    CatererOwner, CateringService, CateringMenu, MenuItem,
    CuisineType, CateringImage, CateringBooking
)

@admin.register(CatererOwner)
class CatererOwnerAdmin(admin.ModelAdmin):
    list_display = ('user', 'mobile', 'status', 'license_number', 'type')
    list_filter = ('status', 'type')
    search_fields = ('user__first_name', 'user__last_name', 'mobile', 'license_number')
    actions = ['approve_caterers', 'reject_caterers']

    def approve_caterers(self, request, queryset):
        updated = queryset.update(status='Approved')
        self.message_user(request, f"{updated} caterer(s) approved.")
    approve_caterers.short_description = "Approve selected Caterers"

    def reject_caterers(self, request, queryset):
        updated = queryset.update(status='Rejected')
        self.message_user(request, f"{updated} caterer(s) rejected.")
    reject_caterers.short_description = "Reject selected Caterers"

@admin.register(CateringService)
class CateringServiceAdmin(admin.ModelAdmin):
    list_display = ('service_name', 'owner', 'city', 'area', 'service_type', 'service_status')
    list_filter = ('service_type', 'city', 'service_status')
    search_fields = ('service_name', 'owner__user__first_name', 'owner__user__last_name')

@admin.register(CateringMenu)
class CateringMenuAdmin(admin.ModelAdmin):
    list_display = ('menu_name', 'service', 'price_per_person', 'is_vegetarian')

@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ('item_name', 'menu', 'is_vegetarian', 'is_vegan', 'is_gluten_free')

@admin.register(CuisineType)
class CuisineTypeAdmin(admin.ModelAdmin):
    list_display = ('name',)

@admin.register(CateringImage)
class CateringImageAdmin(admin.ModelAdmin):
    list_display = ('service', 'is_featured')

@admin.register(CateringBooking)
class CateringBookingAdmin(admin.ModelAdmin):
    list_display = ('service', 'booking_status', 'created_at')
    list_filter = ('booking_status',)
