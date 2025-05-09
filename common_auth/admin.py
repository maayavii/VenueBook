from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings

from owners.models import VenueOwner
from Catering.models import CatererOwner
from decorators.models import DecoratorOwner
from common_auth.models import UserTypeManager

def is_admin(user):
    """Check if user is an admin."""
    return user.is_authenticated and user.is_staff

@login_required
@user_passes_test(is_admin)
def pending_approvals(request):
    """
    View for admin to see all pending service provider approvals
    """
    # Get all email-verified service providers waiting for admin approval
    venue_owners = VenueOwner.objects.filter(status="Email_Verified")
    caterers = CatererOwner.objects.filter(status="Email_Verified") 
    decorators = DecoratorOwner.objects.filter(status="Email_Verified")
    
    context = {
        'venue_owners': venue_owners,
        'caterers': caterers,
        'decorators': decorators,
    }
    
    return render(request, 'admin/pending_approvals.html', context)

@login_required
@user_passes_test(is_admin)
def approve_service_provider(request, provider_type, provider_id):
    """
    View to approve a service provider
    """
    if provider_type == 'venue_owner':
        provider = get_object_or_404(VenueOwner, id=provider_id)
    elif provider_type == 'caterer':
        provider = get_object_or_404(CatererOwner, id=provider_id)
    elif provider_type == 'decorator':
        provider = get_object_or_404(DecoratorOwner, id=provider_id)
    else:
        messages.error(request, "Invalid provider type")
        return redirect('admin:pending_approvals')
    
    # Update status and activate user
    provider.status = "Accept"
    provider.save()
    
    user = provider.user
    user.is_active = True
    user.save()
    
    # Send approval email
    subject = "Your account has been approved"
    message = f"""
    Hello {user.first_name},
    
    We are pleased to inform you that your account has been approved. You can now log in to your account.
    
    Best regards,
    The Event Management Team
    """
    
    send_mail(
        subject,
        message,
        settings.EMAIL_HOST_USER,
        [user.username],
        fail_silently=False,
    )
    
    messages.success(request, f"{provider_type.replace('_', ' ').title()} approved successfully")
    return redirect('admin:pending_approvals')

@login_required
@user_passes_test(is_admin)
def reject_service_provider(request, provider_type, provider_id):
    """
    View to reject a service provider
    """
    if provider_type == 'venue_owner':
        provider = get_object_or_404(VenueOwner, id=provider_id)
    elif provider_type == 'caterer':
        provider = get_object_or_404(CatererOwner, id=provider_id)
    elif provider_type == 'decorator':
        provider = get_object_or_404(DecoratorOwner, id=provider_id)
    else:
        messages.error(request, "Invalid provider type")
        return redirect('admin:pending_approvals')
    
    # Update status
    provider.status = "Reject"
    provider.save()
    
    user = provider.user
    # Keep user inactive
    user.is_active = False
    user.save()
    
    # Send rejection email
    rejection_reason = request.POST.get('rejection_reason', 'Your application did not meet our requirements.')
    
    subject = "Your account application status"
    message = f"""
    Hello {user.first_name},
    
    We regret to inform you that your account application has been rejected for the following reason:
    
    {rejection_reason}
    
    If you have any questions, please contact our support team.
    
    Best regards,
    The Event Management Team
    """
    
    send_mail(
        subject,
        message,
        settings.EMAIL_HOST_USER,
        [user.username],
        fail_silently=False,
    )
    
    messages.success(request, f"{provider_type.replace('_', ' ').title()} rejected successfully")
    return redirect('admin:pending_approvals')

@login_required
@user_passes_test(is_admin)
def view_provider_details(request, provider_type, provider_id):
    """
    View to see details of a service provider
    """
    if provider_type == 'venue_owner':
        provider = get_object_or_404(VenueOwner, id=provider_id)
    elif provider_type == 'caterer':
        provider = get_object_or_404(CatererOwner, id=provider_id)
    elif provider_type == 'decorator':
        provider = get_object_or_404(DecoratorOwner, id=provider_id)
    else:
        messages.error(request, "Invalid provider type")
        return redirect('admin:pending_approvals')
    
    context = {
        'provider': provider,
        'provider_type': provider_type,
    }
    
    return render(request, 'admin/provider_details.html', context)