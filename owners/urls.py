from django.urls import path
from . import views

urlpatterns = [

    path('dashboard/', views.OwnerDashBoard, name='ownerdashboard'),
    path('add-venue/', views.Add_Venue, name='add_venue'),
    path('edit-venue/<int:pid>/', views.EditVenue, name='edit_venue'),
    path('delete-venue/<int:pid>/', views.DeleteVenue, name='delete_venue'),
    path('manage-bookings/', views.ManageBookings, name='manage_bookings'),
    path('update-booking/<int:booking_id>/', views.UpdateBookingStatus, name='update_booking_status'),
    path('set-availability/', views.set_availability, name='set_availability'),
    
]