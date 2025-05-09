from django.contrib import admin
from .models import DecoratorOwner, DecorationService, DecorationImage, DecorationBooking

@admin.register(DecoratorOwner)
class DecoratorOwnerAdmin(admin.ModelAdmin):
    list_display = ('user', 'mobile', 'type', 'status')
    list_filter = ('status', 'type')
    search_fields = ('user__username', 'mobile')
    list_editable = ('status',)

    actions = ['approve_selected', 'reject_selected']

    def approve_selected(self, request, queryset):
        queryset.update(status='Approved')
        self.message_user(request, "Selected decorators marked as approved.")
    approve_selected.short_description = "Approve selected decorators"

    def reject_selected(self, request, queryset):
        queryset.update(status='Rejected')
        self.message_user(request, "Selected decorators marked as rejected.")
    reject_selected.short_description = "Reject selected decorators"
