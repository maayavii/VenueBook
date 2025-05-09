from django.urls import path
from . import views

urlpatterns = [
    # Caterer Authentication URLs

    
    # Caterer Dashboard and Service Management URLs
    path('caterer/dashboard/', views.CatererDashboard, name='caterer_dashboard'),
    path('caterer/service/add/', views.AddCateringService, name='add_catering_service'),
    path('caterer/service/edit/<int:service_id>/', views.EditCateringService, name='edit_catering_service'),
    path('caterer/service/delete/<int:service_id>/', views.DeleteCateringService, name='delete_catering_service'),
    
    # Caterer Menu Management URLs
    path('caterer/menu/add/<int:service_id>/', views.AddCateringMenu, name='add_catering_menu'),
    path('caterer/menu/edit/<int:menu_id>/', views.EditCateringMenu, name='edit_catering_menu'),
    path('caterer/menu/delete/<int:menu_id>/', views.DeleteCateringMenu, name='delete_catering_menu'),
    
    # Caterer Booking Management URLs
    path('caterer/bookings/', views.ManageCateringBookings, name='manage_catering_bookings'),
    path('caterer/booking/update/<int:booking_id>/', views.UpdateCateringBookingStatus, name='update_catering_booking'),
    path('caterer/booking/invoice/<int:booking_id>/', views.download_catering_booking_pdf, name='catering_booking_invoice'),
]