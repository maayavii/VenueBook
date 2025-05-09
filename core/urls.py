from django.urls import path
from . import views

urlpatterns = [
    path('', views.Home, name='home'),
    path('contact/', views.ContactUs, name='contact'),
    path('about/', views.AboutUs, name='about'),
    path('venue/<int:pid>/', views.ViewVenue, name='view_venue'),
]