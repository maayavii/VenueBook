from django.urls import path
from . import views

urlpatterns = [
    path('signup/', views.unified_signup, name='unified_signup'),
    path('login/', views.unified_login, name='unified_login'),

    path('logout/', views.unified_logout, name='logout'),
    path('verify-email/<uuid:token>/', views.verify_email, name='verify_email'),
    path('resend-verification/', views.resend_verification_email, name='resend_verification'),
    path('forgot-password/', views.forgot_password, name='forgot_password'),
    path('reset-password/<uuid:token>/', views.reset_password, name='reset_password'),
    
]
