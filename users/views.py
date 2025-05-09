from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from owners.models import Venue, Booking
from users.models import UserModel
from datetime import datetime, date
import json
from django.core.serializers.json import DjangoJSONEncoder
from django.db.models import Q  # ✅ Required for conflict filtering


# USER HOME - VENUE LISTING
@login_required
def UserHome(request):
    try:
        UserModel.objects.get(user=request.user)

        city = request.GET.get('filterCity')
        name = request.GET.get('filterName')
        min_price = request.GET.get('filterMinPrice')
        max_price = request.GET.get('filterMaxPrice')
        venue_type = request.GET.get('filterType')
        min_capacity = request.GET.get('filterMinCapacity')
        date_filter = request.GET.get('filterDate')

        venues = Venue.objects.filter(
            venue_status="Available",
            owner__status="Approved"
        )

        if city:
            venues = venues.filter(city__icontains=city)

        if name:
            venues = venues.filter(name__icontains=name)

        if min_price:
            venues = venues.filter(price_per_day__gte=min_price)

        if max_price:
            venues = venues.filter(price_per_day__lte=max_price)

        if venue_type:
            venues = venues.filter(venue_type__icontains=venue_type)

        if min_capacity:
            venues = venues.filter(capacity__gte=min_capacity)

        if date_filter:
            try:
                filter_date = datetime.strptime(date_filter, '%Y-%m-%d').date()
                booked_venues = Booking.objects.filter(
                    booking_date=filter_date,
                    booking_status="Confirmed"
                ).values_list('venue_id', flat=True)
                venues = venues.exclude(id__in=booked_venues)
            except ValueError:
                pass

        context = {
            'venues': venues,
            'city': city,
            'venue_type': venue_type,
            'date': date_filter
        }
    except:
        return redirect('userlogin')

    return render(request, "UserPages/UserHome.html", context)
from datetime import datetime, date, timedelta

@login_required
def BookVenue(request, venue_id):
    venue = get_object_or_404(Venue, id=venue_id)
    error = ""

    if request.method == 'POST':
        booking_date = request.POST['booking_date']
        start_time_str = request.POST['start_time']
        end_time_str = request.POST['end_time']

        # Parse times
        start_time = datetime.strptime(start_time_str, "%H:%M").time()
        end_time = datetime.strptime(end_time_str, "%H:%M").time()

        # Calculate duration
        duration = datetime.combine(date.today(), end_time) - datetime.combine(date.today(), start_time)
        duration_hours = duration.total_seconds() / 3600

        # Calculate amount
        total_amount = duration_hours * venue.price_per_hour

        event_type = request.POST['event_type']
        expected_guests = int(request.POST['expected_guests'])
        additional_requirements = request.POST['additional_requirements']

        if expected_guests > venue.capacity:
            error = f"Venue capacity is {venue.capacity}. Please reduce number of guests."
        else:
            conflicting_bookings = Booking.objects.filter(
                venue=venue,
                booking_date=booking_date,
                booking_status="Confirmed"
            ).exclude(
                Q(end_time__lte=start_time) | Q(start_time__gte=end_time)
            )

            if conflicting_bookings.exists():
                error = "already_booked"
            else:
                try:
                    booking = Booking.objects.create(
                        venue=venue,
                        user=request.user,
                        booking_date=booking_date,
                        start_time=start_time,
                        end_time=end_time,
                        total_amount=total_amount,
                        event_type=event_type,
                        expected_guests=expected_guests,
                        additional_requirements=additional_requirements,
                        booking_status="Pending",
                        payment_status="Pending",
                    )

                    
                    return redirect('process_payment', booking.id)
                except Exception as e:
                    error = f"Error creating booking: {str(e)}"

    booked_slots = Booking.objects.filter(
        venue=venue,
        booking_status="Confirmed"
    ).values('booking_date', 'start_time', 'end_time')

    booked_slots_json = json.dumps(list(booked_slots), cls=DjangoJSONEncoder)

    context = {
        'venue': venue,
        'error': error,
        'booked_slots_json': booked_slots_json,
        'min_date': date.today().strftime('%Y-%m-%d')
    }
    return render(request, 'UserPages/BookVenue.html', context)

# USER BOOKINGS
@login_required
def UserBookings(request):
    bookings = Booking.objects.filter(user=request.user).order_by('-created_at')
    context = {'bookings': bookings}
    return render(request, 'UserPages/UserBookings.html', context)

# PROCESS PAYMENT
@login_required
def ProcessPayment(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)

    if booking.payment_status == 'Paid':
        messages.warning(request, 'This booking is already paid')
        return redirect('user_bookings')

    if request.method == 'POST':
        booking.payment_status = 'Paid'
        booking.booking_status = 'Confirmed'
        booking.save()

        messages.success(request, 'Payment successful! Your booking is now confirmed.')
        return redirect('user_bookings')

    context = {
        'booking': booking,
        'payment_amount': booking.total_amount
    }
    return render(request, 'UserPages/Payment.html', context)


# Add these views to your users/views.py file

# DECORATOR VIEWs

from decorators.models import DecorationService, DecorationBooking, DecorationImage

# USER SEARCH DECORATORS
@login_required
def UserSearchDecorators(request):
    city = request.GET.get('filterCity')
    service_type = request.GET.get('filterType')
    min_price = request.GET.get('filterMinPrice')
    max_price = request.GET.get('filterMaxPrice')
    date_filter = request.GET.get('filterDate')
    theme = request.GET.get('filterTheme')
    
    services = DecorationService.objects.filter(
        service_status="Available",
        owner__status="Approved"
    )
    
    if city:
        services = services.filter(city__icontains=city)
    
    if service_type:
        services = services.filter(service_type=service_type)
    
    if min_price:
        services = services.filter(base_price__gte=min_price)
    
    if max_price:
        services = services.filter(base_price__lte=max_price)
    
    if theme:
        services = services.filter(themes_available__icontains=theme)
    
    if date_filter:
        try:
            filter_date = datetime.strptime(date_filter, '%Y-%m-%d').date()
            booked_services = DecorationBooking.objects.filter(
                booking_date=filter_date,
                booking_status="Confirmed"
            ).values_list('service_id', flat=True)
            services = services.exclude(id__in=booked_services)
        except ValueError:
            pass
    
    context = {
        'services': services,
        'city': city,
        'service_type': service_type,
        'theme': theme,
        'date': date_filter,
        'service_types': dict(DecorationService.DECORATION_TYPES)
    }
    return render(request, "UserPages/SearchDecorators.html", context)


# VIEW DECORATOR SERVICE DETAILS
@login_required
def ViewDecoratorService(request, service_id):
    service = get_object_or_404(DecorationService, id=service_id)
    images = DecorationImage.objects.filter(service=service)
    
    context = {
        'service': service,
        'images': images
    }
    return render(request, "UserPages/ViewDecoratorService.html", context)


# BOOK DECORATION SERVICE
@login_required
def BookDecorationService(request, service_id):
    service = get_object_or_404(DecorationService, id=service_id)
    error = ""
    
    # Calculate pricing for different venue sizes
    base_price = service.base_price
    medium_price = round(float(base_price) * 1.5, 2)
    large_price = round(base_price * 2, 2)
    
    if request.method == 'POST':
        booking_date = request.POST['booking_date']
        event_time = request.POST['event_time']
        event_type = request.POST['event_type']
        venue_address = request.POST['venue_address']
        venue_size = request.POST['venue_size']
        additional_requirements = request.POST['additional_requirements']
        
        # Check if the decorator is already booked for this date
        existing_bookings = DecorationBooking.objects.filter(
            service=service,
            booking_date=booking_date,
            booking_status__in=["Pending", "Confirmed"]
        )
        
        if existing_bookings.exists():
            error = "already_booked"
        else:
            try:
                # Calculate price based on venue size and base price
                venue_size_int = int(venue_size)
                
                # Simple pricing model: base price + additional fee for larger venues
                if venue_size_int <= 1000:  # Small venue
                    total_price = base_price
                elif venue_size_int <= 3000:  # Medium venue
                    total_price = medium_price
                else:  # Large venue
                    total_price = large_price
                
                booking = DecorationBooking.objects.create(
                    user=request.user,
                    service=service,
                    booking_date=booking_date,
                    event_time=event_time,
                    event_type=event_type,
                    venue_address=venue_address,
                    venue_size=venue_size,
                    additional_requirements=additional_requirements,
                    total_amount=total_price,
                    booking_status="Pending",
                    payment_status="Pending"
                )
                
                return redirect('process_decoration_payment', booking.id)
            except Exception as e:
                error = f"Error creating booking: {str(e)}"
    
    booked_dates = DecorationBooking.objects.filter(
        service=service,
        booking_status__in=["Pending", "Confirmed"]
    ).values_list('booking_date', flat=True)
    
    context = {
        'service': service,
        'error': error,
        'booked_dates': json.dumps([str(date) for date in booked_dates], cls=DjangoJSONEncoder),
        'min_date': date.today().strftime('%Y-%m-%d'),
        'medium_price': medium_price,
        'large_price': large_price
    }
    return render(request, 'UserPages/BookDecorationService.html', context)

# USER DECORATION BOOKINGS
@login_required
def UserDecorationBookings(request):
    bookings = DecorationBooking.objects.filter(user=request.user).order_by('-created_at')
    context = {'bookings': bookings}
    return render(request, 'UserPages/UserDecorationBookings.html', context)

@login_required
def ProcessDecorationPayment(request, booking_id):
    booking = get_object_or_404(DecorationBooking, id=booking_id, user=request.user)

    if booking.payment_status == 'Paid':
        messages.warning(request, 'This booking is already paid')
        return redirect('user_decoration_bookings')

    if request.method == 'POST':
        payment_method = request.POST.get('payment_method')

        if payment_method == 'pay_now':
            # Here, normally integrate with payment gateway
            booking.payment_status = 'Paid'
            booking.booking_status = 'Confirmed'
            booking.save()
            messages.success(request, 'Payment successful! Your decoration booking is confirmed.')
        elif payment_method == 'pay_later':
            booking.payment_status = 'Pending'
            booking.booking_status = 'Confirmed'
            booking.save()
            messages.info(request, 'You chose to pay later. Your booking is confirmed but payment is pending.')

        return redirect('user_decoration_bookings')

    context = {
        'booking': booking,
        'payment_amount': booking.total_amount
    }
    return render(request, 'UserPages/DecorationPayment.html', context)

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.db.models import Q
from datetime import datetime, date
import json
from django.core.serializers.json import DjangoJSONEncoder

from Catering.models import CateringService, CateringMenu, CateringBooking, CuisineType

# USER SEARCH CATERERS
@login_required
def UserSearchCaterers(request):
    city = request.GET.get('filterCity')
    service_type = request.GET.get('filterType')
    min_price = request.GET.get('filterMinPrice')
    max_price = request.GET.get('filterMaxPrice')
    date_filter = request.GET.get('filterDate')
    cuisine = request.GET.get('filterCuisine')
    vegetarian = request.GET.get('filterVegetarian')
    vegan = request.GET.get('filterVegan')
    gluten_free = request.GET.get('filterGlutenFree')
    
    services = CateringService.objects.filter(
        service_status="Available",
        owner__status="Approved"
    )
    
    if city:
        services = services.filter(city__icontains=city)
    
    if service_type:
        services = services.filter(service_type=service_type)
    
    if min_price:
        services = services.filter(base_price_per_person__gte=min_price)
    
    if max_price:
        services = services.filter(base_price_per_person__lte=max_price)
    
    if cuisine:
        services = services.filter(cuisine_types__id=cuisine)
    
    if vegetarian:
        services = services.filter(vegetarian_available=True)
    
    if vegan:
        services = services.filter(vegan_available=True)
    
    if gluten_free:
        services = services.filter(gluten_free_available=True)
    
    if date_filter:
        try:
            filter_date = datetime.strptime(date_filter, '%Y-%m-%d').date()
            booked_services = CateringBooking.objects.filter(
                booking_date=filter_date,
                booking_status__in=["Pending", "Confirmed"]
            ).values_list('service_id', flat=True)
            services = services.exclude(id__in=booked_services)
        except ValueError:
            pass
    
    context = {
        'services': services,
        'city': city,
        'service_type': service_type,
        'cuisine': cuisine,
        'date': date_filter,
        'cuisine_types': CuisineType.objects.all(),
        'service_types': dict(CateringService.SERVICE_TYPES)
    }
    return render(request, "UserPages/SearchCaterers.html", context)

# VIEW CATERER SERVICE DETAILS
@login_required
def ViewCatererService(request, service_id):
    service = get_object_or_404(CateringService, id=service_id)
    images = service.images.all()
    menus = service.menus.all()
    
    context = {
        'service': service,
        'images': images,
        'menus': menus,
        'cuisine_types': service.cuisine_types.all()
    }
    return render(request, "UserPages/ViewCatererService.html", context)

# BOOK CATERING SERVICE
@login_required
def BookCateringService(request, service_id):
    service = get_object_or_404(CateringService, id=service_id)
    error = ""
    
    if request.method == 'POST':
        booking_date = request.POST['booking_date']
        event_time = request.POST['event_time']
        event_type = request.POST['event_type']
        venue_address = request.POST['venue_address']
        number_of_guests = request.POST['number_of_guests']
        menu_id = request.POST.get('menu')
        special_requirements = request.POST['special_requirements']
        
        # Validate number of guests
        try:
            number_of_guests = int(number_of_guests)
            if number_of_guests < service.min_guests:
                error = f"Minimum guests required is {service.min_guests}"
            elif number_of_guests > service.max_guests:
                error = f"Maximum guests allowed is {service.max_guests}"
        except ValueError:
            error = "Invalid number of guests"
        
        if not error:
            # Check if the caterer is already booked for this date
            existing_bookings = CateringBooking.objects.filter(
                service=service,
                booking_date=booking_date,
                booking_status__in=["Pending", "Confirmed"]
            )
            
            if existing_bookings.exists():
                error = "already_booked"
            else:
                try:
                    # Get selected menu if any
                    menu = None
                    price_per_person = service.base_price_per_person
                    if menu_id:
                        menu = CateringMenu.objects.get(id=menu_id)
                        price_per_person = menu.price_per_person
                    
                    total_price = price_per_person * number_of_guests
                    
                    booking = CateringBooking.objects.create(
                        user=request.user,
                        service=service,
                        menu=menu,
                        booking_date=booking_date,
                        event_time=event_time,
                        event_type=event_type,
                        venue_address=venue_address,
                        number_of_guests=number_of_guests,
                        special_requirements=special_requirements,
                        total_amount=total_price,
                        booking_status="Pending",
                        payment_status="Pending"
                    )
                    
                    return redirect('process_catering_payment', booking.id)
                except Exception as e:
                    error = f"Error creating booking: {str(e)}"
    
    booked_dates = CateringBooking.objects.filter(
        service=service,
        booking_status__in=["Pending", "Confirmed"]
    ).values_list('booking_date', flat=True)
    
    context = {
        'service': service,
        'menus': service.menus.all(),
        'error': error,
        'booked_dates': json.dumps([str(date) for date in booked_dates], cls=DjangoJSONEncoder),
        'min_date': date.today().strftime('%Y-%m-%d'),
        'min_guests': service.min_guests,
        'max_guests': service.max_guests
    }
    return render(request, 'UserPages/BookCateringService.html', context)

# USER CATERING BOOKINGS
@login_required
def UserCateringBookings(request):
    bookings = CateringBooking.objects.filter(user=request.user).order_by('-created_at')
    context = {'bookings': bookings}
    return render(request, 'UserPages/UserCateringBookings.html', context)

@login_required
def ProcessCateringPayment(request, booking_id):
    booking = get_object_or_404(CateringBooking, id=booking_id, user=request.user)

    if booking.payment_status == 'Paid':
        messages.warning(request, 'This booking is already paid')
        return redirect('user_catering_bookings')

    if request.method == 'POST':
        payment_method = request.POST.get('payment_method')

        if payment_method == 'pay_now':
            # Here, normally integrate with payment gateway
            booking.payment_status = 'Paid'
            booking.booking_status = 'Confirmed'
            booking.save()
            messages.success(request, 'Payment successful! Your catering booking is confirmed.')
        elif payment_method == 'pay_later':
            booking.payment_status = 'Pending'
            booking.booking_status = 'Confirmed'
            booking.save()
            messages.info(request, 'You chose to pay later. Your booking is confirmed but payment is pending.')

        return redirect('user_catering_bookings')

    context = {
        'booking': booking,
        'payment_amount': booking.total_amount
    }
    return render(request, 'UserPages/CateringPayment.html', context)