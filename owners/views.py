from django.shortcuts import render
from django.utils import timezone
import calendar
# Create your views here.
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from .models import VenueOwner, Venue, Booking
from core.models import VenueImage
from django.db.models import Sum, Q
from datetime import datetime, date
import json
from django.core.serializers.json import DjangoJSONEncoder

# OWNER DASHBOARD
@login_required(login_url='ownerlogin')
def OwnerDashBoard(request):
    user = request.user
    owner = VenueOwner.objects.get(user=user)
    venues = Venue.objects.filter(owner=owner)
    
    venue_ids = venues.values_list('id', flat=True)
    all_bookings = Booking.objects.filter(venue_id__in=venue_ids).order_by('-booking_date')
    
    pending_bookings_count = all_bookings.filter(booking_status="Pending").count()
    confirmed_bookings_count = all_bookings.filter(booking_status="Confirmed").count()
    cancelled_bookings_count = all_bookings.filter(booking_status="Cancelled").count()


     # Revenue calculations
    total_revenue = all_bookings.filter(payment_status="Paid").aggregate(Sum('total_amount'))['total_amount__sum'] or 0
    monthly_revenue = all_bookings.filter(
        payment_status="Paid",
        booking_date__month=timezone.now().month,
        booking_date__year=timezone.now().year
    ).aggregate(Sum('total_amount'))['total_amount__sum'] or 0
    
    today = timezone.now().date()
    todays_bookings = all_bookings.filter(booking_date=today).count()
    current_month = timezone.now().month
    current_year = timezone.now().year
    monthly_bookings = all_bookings.filter(
        booking_date__month=current_month,
        booking_date__year=current_year
    ).count()
    # Occupancy calculations
    _, days_in_month = calendar.monthrange(current_year, current_month)
    total_possible_days = venues.count() * days_in_month
    confirmed_bookings_this_month = all_bookings.filter(
        booking_status="Confirmed",
        booking_date__month=current_month,
        booking_date__year=current_year
    ).count()
    
    occupancy_rate = 0
    if total_possible_days > 0:
        occupancy_rate = round((confirmed_bookings_this_month / total_possible_days) * 100, 1)
    
   
    
    total_revenue = all_bookings.filter(payment_status="Paid").aggregate(Sum('total_amount'))['total_amount__sum'] or 0
    
    context = {
        'venues': venues,
        'bookings': all_bookings[:10],
        'venue_count': venues.count(),
        'pending_bookings': pending_bookings_count,
        'confirmed_bookings': confirmed_bookings_count,
        'cancelled_bookings': cancelled_bookings_count,
        'total_bookings': all_bookings.count(),
        'total_revenue': total_revenue,
        'monthly_revenue': monthly_revenue,
        
        # Time-based metrics
        'todays_bookings': todays_bookings,
        'monthly_bookings': monthly_bookings,
        
        # Performance metrics
        'occupancy_rate': occupancy_rate,
    }
    
    return render(request, "OwnerPages/OwnerDashboard.html", context)

# ADD VENUE
@login_required(login_url='ownerlogin')
def Add_Venue(request):
    error = ""
    if request.method == 'POST':
        try:
            name = request.POST['name']
            add = request.POST['address']
            cont = request.POST['contact']
            price = request.POST['price_per_hour']
            vtype = request.POST['venue_type']
            capacity = request.POST['capacity']
            img = request.FILES['image']
            c = request.POST['city']
            amenities = request.POST['amenities']
            des = request.POST['desc']
            user = request.user
            owner = VenueOwner.objects.get(user=user)
            
            venue = Venue.objects.create(
                owner=owner,
                name=name,
                address=add,
                contact=cont,
                price_per_hour=price,
                venue_type=vtype,
                capacity=capacity,
                image=img,
                city=c,
                amenities=amenities,
                desc=des,
                venue_status="Available"
            )
           
            if 'additional_images' in request.FILES:
                additional_images = request.FILES.getlist('additional_images')
                for image in additional_images:
                    VenueImage.objects.create(venue=venue, image=image)
               
            error = "no"
        except Exception as e:
            error = str(e)
    
    context = {'error': error}
    return render(request, 'OwnerPages/AddVenue.html', context)

# EDIT VENUE
@login_required(login_url='ownerlogin')
def EditVenue(request, pid):
    venue = Venue.objects.get(id=pid)
    error = ""
    
    if request.method == 'POST':
        try:
            venue.name = request.POST['name']
            venue.address = request.POST['address']
            venue.contact = request.POST['contact']
            venue.price_per_hour = request.POST['price_per_hour']
            venue.venue_type = request.POST['venue_type']
            venue.capacity = request.POST['capacity']
            venue.city = request.POST['city']
            venue.amenities = request.POST['amenities']
            venue.desc = request.POST['desc']
            venue.venue_status = request.POST['status']
            
            if 'image' in request.FILES:
                venue.image = request.FILES['image']
            
            venue.save()
            
            if 'additional_images' in request.FILES:
                additional_images = request.FILES.getlist('additional_images')
                for image in additional_images:
                    VenueImage.objects.create(venue=venue, image=image)
            
            error = "no"
        except Exception as e:
            error = str(e)
    
    context = {'venue': venue, 'error': error}
    return render(request, 'OwnerPages/EditVenue.html', context)

# DELETE VENUE
@login_required(login_url='ownerlogin')
def DeleteVenue(request, pid):
    venue = Venue.objects.get(id=pid)
    venue.delete()
    return redirect('ownerdashboard')

# MANAGE BOOKINGS
@login_required(login_url='ownerlogin')
def ManageBookings(request):
    user = request.user
    owner = VenueOwner.objects.get(user=user)
    venues = Venue.objects.filter(owner=owner)
    venue_ids = venues.values_list('id', flat=True)
    
    venue_id = request.GET.get('venue')
    status = request.GET.get('status')
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    
    bookings = Booking.objects.filter(venue_id__in=venue_ids).order_by('-booking_date')
    
    if venue_id:
        bookings = bookings.filter(venue_id=venue_id)
    
    if status:
        bookings = bookings.filter(booking_status=status)
    
    if date_from:
        bookings = bookings.filter(booking_date__gte=date_from)
    
    if date_to:
        bookings = bookings.filter(booking_date__lte=date_to)
    
    context = {
        'bookings': bookings,
        'venues': venues,
        'selected_venue': venue_id,
        'selected_status': status
    }
    return render(request, 'OwnerPages/ManageBookings.html', context)

# UPDATE BOOKING STATUS
@login_required(login_url='ownerlogin')
def UpdateBookingStatus(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    
    if booking.venue.owner.user != request.user:
        messages.error(request, "You don't have permission to update this booking.")
        return redirect('manage_bookings')
    
    if request.method == 'POST':
        old_status = booking.booking_status
        booking_status = request.POST.get('booking_status')
        payment_status = request.POST.get('payment_status')
        
        if booking_status:
            booking.booking_status = booking_status
        
        if payment_status:
            booking.payment_status = payment_status
            
        booking.save()
            
        messages.success(request, "Booking status updated successfully!")
        
    return redirect('manage_bookings')

from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages

@login_required
@require_POST
def set_availability(request):
    venue_id = request.POST.get('venue_id')
    start_date = request.POST.get('start_date')
    end_date = request.POST.get('end_date')
    status = request.POST.get('status')
    
    # Get the venue (ensure it belongs to the current owner)
    venue = get_object_or_404(Venue, id=venue_id, owner=request.user)
    
    # Here you would implement your availability setting logic
    # For example:
    try:
        # Create or update availability records
        # This is just a placeholder - implement your actual logic
        messages.success(request, f"Availability for {venue.name} updated successfully!")
    except Exception as e:
        messages.error(request, f"Error updating availability: {str(e)}")
    
    return redirect('owner_dashboard')  # Redirect back to dashboard
