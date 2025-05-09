# decorators/urls.py

from django.urls import path
from . import views
app_name = 'decorators'

urlpatterns = [
    # Decorator auth URLs
    
    
    # Decorator dashboard URLs
    path('dashboard/', views.DecoratorDashboard, name='decorator_dashboard'),
    path('add-service/', views.AddDecorationService, name='add_decoration_service'),
    path('edit-service/<int:service_id>/', views.EditDecorationService, name='edit_decoration_service'),
    path('delete-service/<int:service_id>/', views.DeleteDecorationService, name='delete_decoration_service'),
    path('manage-bookings/', views.ManageDecorationBookings, name='manage_decoration_bookings'),
    path('update-booking-status/<int:booking_id>/', views.UpdateDecorationBookingStatus, name='update_decoration_booking_status'),
    path('booking/<int:booking_id>/download/', views.download_booking_pdf, name='download_booking_pdf'),

]