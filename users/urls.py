from django.urls import path
from . import views

urlpatterns = [

    path('home/', views.UserHome, name='userhome'),
    path('book-venue/<int:venue_id>/', views.BookVenue, name='book_venue'),
    path('bookings/', views.UserBookings, name='user_bookings'),
    path('payment/<int:booking_id>/', views.ProcessPayment, name='process_payment'),

    # decorator urls

path('search-decorators/', views.UserSearchDecorators, name='search_decorators'),
path('view-decorator-service/<int:service_id>/', views.ViewDecoratorService, name='view_decorator_service'),
path('book-decoration-service/<int:service_id>/', views.BookDecorationService, name='book_decoration_service'),
path('decoration-bookings/', views.UserDecorationBookings, name='user_decoration_bookings'),
path('process-decoration-payment/<int:booking_id>/', views.ProcessDecorationPayment, name='process_decoration_payment'),

  path('catering/search/', views.UserSearchCaterers, name='search_caterers'),
    path('catering/view/<int:service_id>/', views.ViewCatererService, name='view_caterer_service'),
    path('catering/book/<int:service_id>/', views.BookCateringService, name='book_catering_service'),
    path('catering/payment/<int:booking_id>/', views.ProcessCateringPayment, name='process_catering_payment'),
    path('catering/my-bookings/', views.UserCateringBookings, name='user_catering_bookings'),


]