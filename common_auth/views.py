from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
import random
import uuid
from django.core.mail import send_mail
from django.conf import settings
from django.urls import reverse
from django.contrib.sites.shortcuts import get_current_site
from users.models import UserModel
from owners.models import VenueOwner
from Catering.models import CatererOwner
from decorators.models import DecoratorOwner
from .models import AuthenticationLog, RegistrationOTP, UserSession, UserTypeManager, UserVerification, PasswordResetToken


# Helper function for sending verification emails
def send_verification_email(request, user):
    """Send verification email to user with activation link."""
    # Create verification token
    verification = UserVerification.objects.create(user=user)
    
    # Get current site domain
    current_site = get_current_site(request)
    domain = current_site.domain
    
    # Create verification URL
    verification_url = f"http://{domain}{reverse('verify_email', args=[str(verification.verification_token)])}"
    
    # Email subject and message
    subject = "Please verify your email address"
    message = f"""
    Hello {user.first_name},
    
    Thank you for signing up! Please click on the link below to verify your email address:
    
    {verification_url}
    
    This link will expire in 24 hours.
    
    If you didn't sign up for this account, you can ignore this email.
    
    Best regards,
    The Event Management Team
    """
    
    # Send email
    send_mail(
        subject,
        message,
        settings.EMAIL_HOST_USER,
        [user.username],  # Since username is email in your implementation
        fail_silently=False,
    )


def unified_signup(request):
    context = {
        'error': '',
        'step': 1,  # Start with step 1
        'user_type': '',
        'form_data': {}
    }
    
    if request.method == 'POST':
        # Handle step 1 - User type selection
        if 'step' in request.POST and request.POST['step'] == '1':
            user_type = request.POST.get('user_type', '')
            if not user_type:
                context['error'] = "Please select a user type"
                return render(request, 'common_auth/signup.html', context)
            
            # Move to step 2 with the selected user type
            context['step'] = 2
            context['user_type'] = user_type
            return render(request, 'common_auth/signup.html', context)
        
        # Handle step 2 - Collect all form data and create user
        elif 'step' in request.POST and request.POST['step'] == '2':
            # Common fields for all user types
            f = request.POST.get('fname', '')
            l = request.POST.get('lname', '')
            p = request.POST.get('pwd', '')
            e = request.POST.get('email', '')
            con = request.POST.get('contact', '')
            cp = request.POST.get('cpwd', '')
            user_type = request.POST.get('user_type', '')
            
            # Save form data in case we need to redisplay the form
            context['form_data'] = request.POST
            context['user_type'] = user_type
            context['step'] = 2  # Stay on step 2 if there are errors
            
            # Validate inputs
            if not all([f, l, p, e, con, cp, user_type]):
                context['error'] = "All fields are required"
                return render(request, 'common_auth/signup.html', context)
            
            # Check if the email already exists
            user_exists = User.objects.filter(username=e).exists()
            if user_exists:
                context['error'] = "Email already exists"
                return render(request, 'common_auth/signup.html', context)
            
            if p != cp:
                context['error'] = "Passwords don't match"
                return render(request, 'common_auth/signup.html', context)
            
            try:
                # Create the base user - ALL users are inactive until email verification
                user = User.objects.create_user(
                    first_name=f, 
                    last_name=l, 
                    username=e, 
                    password=p,
                    is_active=False  # ALL users start as inactive until email verification
                )
                
                # Create the appropriate user profile based on type
                if user_type == 'user':
                    UserModel.objects.create(
                        user=user, 
                        mobile=con, 
                        type='user', 
                        status="Pending"  # Status pending until email verification
                    )
                    
                elif user_type == 'venue_owner':
                    license_num = request.POST.get('license_number', '')
                    id_proof = request.FILES.get('id_proof')

                    if not license_num or not id_proof:
                        context['error'] = "License number and ID proof are required"
                        # Clean up the created user since we're aborting
                        user.delete()
                        return render(request, 'common_auth/signup.html', context)

                    VenueOwner.objects.create(
                        user=user,
                        mobile=con,
                        license_number=license_num,
                        id_proof=id_proof,
                        type='Owner',
                        status="Pending"  # Remains pending after email verification until admin approves
                    )
                    
                elif user_type == 'caterer':
                    address = request.POST.get('address', 'Not provided')
                    license_num = request.POST.get('license_number', '')
                    id_proof = request.FILES.get('id_proof')

                    if not license_num or not id_proof:
                        context['error'] = "License number and ID proof are required"
                        # Clean up the created user since we're aborting
                        user.delete()
                        return render(request, 'common_auth/signup.html', context)

                    CatererOwner.objects.create(
                        user=user,
                        mobile=con,
                        address=address,
                        license_number=license_num,
                        id_proof=id_proof,
                        type='Caterer',
                        status="Pending"  # Remains pending after email verification until admin approves
                    )
                    
                elif user_type == 'decorator':
                    address = request.POST.get('address', 'Not provided')
                    license_num = request.POST.get('license_number', '')
                    id_proof = request.FILES.get('id_proof')

                    if not license_num or not id_proof:
                        context['error'] = "License number and ID proof are required"
                        # Clean up the created user since we're aborting
                        user.delete()
                        return render(request, 'common_auth/signup.html', context)

                    DecoratorOwner.objects.create(
                        user=user,
                        mobile=con,
                        address=address,
                        license_number=license_num,
                        id_proof=id_proof,
                        type='Decorator',
                        status="Pending"  # Remains pending after email verification until admin approves
                    )
                
                # Send verification email for ALL user types
                send_verification_email(request, user)
                
                # Set success message based on user type
                if user_type == 'user':
                    verification_message = "Account created successfully! Please check your email to verify your account."
                else:
                    verification_message = "Account created successfully! Please check your email to verify your account. After email verification, your account will require admin approval."
                
                context['error'] = "no"
                context['step'] = 3  # Success step
                context['verification_message'] = verification_message
                
            except Exception as e:
                context['error'] = str(e)
    
    return render(request, 'common_auth/signup.html', context)


def verify_email(request, token):
    """Verify user email with the provided token."""
    try:
        verification = get_object_or_404(UserVerification, verification_token=token, is_verified=False)
        
        # Check if token is expired (24 hours validity)
        if timezone.now() > verification.token_created_at + timedelta(hours=24):
            return render(request, 'common_auth/verification_failed.html', {
                'message': 'Verification link has expired. Please request a new one.'
            })
        
        # Verify the user's email
        user = verification.user
        user.is_active = True  # Activate the user account
        user.save()
        
        # Mark verification as completed
        verification.is_verified = True
        verification.save()
        
        # Get user type to provide appropriate response
        user_type_manager = UserTypeManager()
        user_type, user_profile = user_type_manager.get_user_type(user)
        
        context = {
            'user_type': user_type,
            'requires_approval': user_type != 'user'
        }
        
        # Update user model status for regular users only
        if user_type == 'user':
            try:
                user_model = UserModel.objects.get(user=user)
                user_model.status = "Accept"  # Regular users are accepted after email verification
                user_model.save()
            except UserModel.DoesNotExist:
                pass
            
            context['message'] = "Your email has been verified successfully! You can now log in."
        else:
            # For other user types, inform them about admin verification
            context['message'] = "Your email has been verified successfully! Your account now requires admin approval before you can log in."
        
        return render(request, 'common_auth/verification_success.html', context)
    
    except Exception as e:
        return render(request, 'common_auth/verification_failed.html', {
            'message': f'Verification failed. {str(e)}'
        })


def unified_login(request):
    error = ""
    if request.method == 'POST':
        e = request.POST['email']
        p = request.POST['pwd']
        
        # Log the login attempt
        log_entry = AuthenticationLog(
            username_attempted=e,
            ip_address=get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', '')
        )
        
        user = authenticate(username=e, password=p)
        
        if user:
            # First check if the user account is active (email verified)
            if not user.is_active:
                error = "Please verify your email address before logging in"
                log_entry.success = False
                log_entry.save()
                return render(request, 'common_auth/login.html', {'error': error})
            
            # Get user type
            user_type_manager = UserTypeManager()
            user_type, user_profile = user_type_manager.get_user_type(user)
            
            if user_type and user_profile:
                # Check if the account requires admin approval and it's still pending
                if user_type != 'user' and hasattr(user_profile, 'status') and user_profile.status == "Pending":
                    error = "Your account is pending admin approval"
                    log_entry.success = False
                    log_entry.save()
                else:
                    login(request, user)
                    
                    # Log successful login
                    log_entry.user = user
                    log_entry.success = True
                    log_entry.save()
                    
                    # Create session record
                    UserSession.objects.create(
                        user=user,
                        session_key=request.session.session_key or 'unknown',
                        ip_address=get_client_ip(request),
                        user_agent=request.META.get('HTTP_USER_AGENT', '')
                    )
                    
                    # Redirect based on user type
                    if user_type == 'user':
                        return redirect('userhome')
                    elif user_type == 'venue_owner':
                        return redirect('ownerdashboard')
                    elif user_type == 'caterer':
                        return redirect('caterer_dashboard')
                    elif user_type == 'decorator':
                        return redirect('decorators:decorator_dashboard')
            else:
                error = "Account type not found"
                log_entry.success = False
                log_entry.save()
        else:
            error = "Invalid login credentials"
            
            # Log failed login attempt
            log_entry.success = False
            log_entry.save()
    
    return render(request, 'common_auth/login.html', {'error': error})


def resend_verification_email(request):
    """Handle resending verification emails for users who didn't receive or whose links expired"""
    if request.method == 'POST':
        email = request.POST.get('email')
        try:
            user = User.objects.get(username=email)
            
            # Only resend if account is not active
            if not user.is_active:
                # Delete any existing verification tokens
                UserVerification.objects.filter(user=user, is_verified=False).delete()
                
                # Send new verification email
                send_verification_email(request, user)
                
                return render(request, 'common_auth/verification_email_sent.html', {
                    'message': 'A new verification email has been sent to your email address.'
                })
            else:
                # User is already verified
                return render(request, 'common_auth/verification_email_sent.html', {
                    'message': 'Your account is already verified. You can log in now.'
                })
                
        except User.DoesNotExist:
            # Don't reveal if email exists
            return render(request, 'common_auth/verification_email_sent.html', {
                'message': 'If this email exists in our system, a verification email has been sent.'
            })
    
    return render(request, 'common_auth/resend_verification.html')


def unified_logout(request):
    if request.user.is_authenticated:
        # Update the user session record
        UserSession.objects.filter(
            user=request.user,
            session_key=request.session.session_key or 'unknown',
            logout_time__isnull=True
        ).update(logout_time=timezone.now())
        
        logout(request)
    return redirect('home')


# Helper functions
def get_client_ip(request):
    """Get the client's IP address from the request."""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def forgot_password(request):
    """View for password reset request form"""
    if request.method == 'POST':
        email = request.POST.get('email')
        try:
            user = User.objects.get(username=email)  # Since username is email in your implementation
            
            # Create password reset token
            reset_token = PasswordResetToken.objects.create(user=user)
            
            # Get current site domain
            current_site = get_current_site(request)
            domain = current_site.domain
            
            # Create reset URL
            reset_url = f"http://{domain}{reverse('reset_password', args=[str(reset_token.token)])}"
            
            # Email subject and message
            subject = "Password Reset Request"
            message = f"""
            Hello {user.first_name},
            
            You have requested to reset your password. Please click on the link below to reset your password:
            
            {reset_url}
            
            This link will expire in 24 hours.
            
            If you didn't request this password reset, you can ignore this email.
            
            Best regards,
            The Event Management Team
            """
            
            # Send email
            send_mail(
                subject,
                message,
                settings.EMAIL_HOST_USER,
                [user.username],
                fail_silently=False,
            )
            
            return render(request, 'common_auth/forgot_password_sent.html')
            
        except User.DoesNotExist:
            # We don't want to reveal whether an email exists in our system
            # So we show the same confirmation page regardless
            return render(request, 'common_auth/forgot_password_sent.html')
    
    return render(request, 'common_auth/forgot_password.html')


def reset_password(request, token):
    """View for password reset form"""
    try:
        # Find the token
        reset_token = get_object_or_404(PasswordResetToken, token=token, is_used=False)
        
        # Check if token is valid
        if not reset_token.is_valid():
            return render(request, 'common_auth/reset_password_failed.html', {
                'message': 'Reset link has expired. Please request a new one.'
            })
        
        if request.method == 'POST':
            password = request.POST.get('password')
            confirm_password = request.POST.get('confirm_password')
            
            if not password or not confirm_password:
                return render(request, 'common_auth/reset_password.html', {
                    'error': 'Both fields are required',
                    'token': token
                })
            
            if password != confirm_password:
                return render(request, 'common_auth/reset_password.html', {
                    'error': "Passwords don't match",
                    'token': token
                })
            
            # Change the password
            user = reset_token.user
            user.set_password(password)
            user.save()
            
            # Mark token as used
            reset_token.is_used = True
            reset_token.save()
            
            # Log the password change
            AuthenticationLog.objects.create(
                user=user,
                username_attempted=user.username,
                success=True,
                ip_address=get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', ''),
                action='password_reset'
            )
            
            return render(request, 'common_auth/reset_password_success.html')
        
        return render(request, 'common_auth/reset_password.html', {'token': token})
        
    except Exception as e:
        return render(request, 'common_auth/reset_password_failed.html', {
            'message': f'Password reset failed. {str(e)}'
        })