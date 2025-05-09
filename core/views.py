from django.shortcuts import render

# Create your views here.
from django.shortcuts import render
from .models import Contact
from django.shortcuts import render, redirect, get_object_or_404
from  owners.models import *
# HOME PAGE FUNCTION
def Home(request):
    venues = Venue.objects.filter(venue_status="Available")[:5]  # Featured venues
    context = {'venues': venues}
    return render(request, 'Home.html', context)

# CONTACT US FUNCTION
def ContactUs(request):
    error = ""
    if request.method == 'POST':
        name = request.POST['name']
        email = request.POST['email']
        subject = request.POST['sub']
        message = request.POST['msg']

        try:
            Contact.objects.create(name=name, email=email, subject=subject, message=message)
            error = "no"
        except:
            error = "yes"
    context = {'error': error}
    return render(request, 'ContactUs.html', context)

# ABOUT US FUNCTION
def AboutUs(request):
    return render(request, "AboutUs.html")

# VIEW VENUE DETAILS
def ViewVenue(request, pid):
    venue = get_object_or_404(Venue, id=pid)
    
    # Get all confirmed bookings for this venue with both date and time info
    bookings = Booking.objects.filter(
        venue=venue,
        booking_status="Confirmed"
    ).values('booking_date', 'start_time', 'end_time')
    
    # Create a list of booking information with dates and times
    booking_info = []
    for booking in bookings:
        date_str = booking['booking_date'].strftime('%Y-%m-%d')
        start_time = booking['start_time'].strftime('%H:%M')
        end_time = booking['end_time'].strftime('%H:%M')
        
        booking_info.append({
            'date': date_str,
            'time_range': f"{start_time} - {end_time}"
        })
    
    # Also keep a simple list of just dates for backward compatibility
    booked_dates = [booking['booking_date'] for booking in bookings]
    
    context = {
        'venue': venue,
        'booked_dates': list(booked_dates),
        'booking_info': booking_info
    }
    return render(request, 'ViewVenue.html', context)

