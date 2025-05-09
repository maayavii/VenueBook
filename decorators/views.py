from django.shortcuts import render

# Create your views here.
# views.py for decorators app

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.utils import timezone
from django.db.models import Sum, Q
from datetime import datetime, date
import calendar
import json
from django.core.serializers.json import DjangoJSONEncoder

from .models import DecoratorOwner, DecorationService, DecorationImage, DecorationBooking

# DECORATOR DASHBOARD
@login_required
def DecoratorDashboard(request):
    user = request.user
    decorator = DecoratorOwner.objects.get(user=user)
    services = DecorationService.objects.filter(owner=decorator)
    
    service_ids = services.values_list('id', flat=True)
    all_bookings = DecorationBooking.objects.filter(service_id__in=service_ids).order_by('-booking_date')
    
    pending_bookings_count = all_bookings.filter(booking_status="Pending").count()
    confirmed_bookings_count = all_bookings.filter(booking_status="Confirmed").count()
    cancelled_bookings_count = all_bookings.filter(booking_status="Cancelled").count()
    completed_bookings_count = all_bookings.filter(booking_status="Completed").count()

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
    
    context = {
        'services': services,
        'bookings': all_bookings[:10],
        'service_count': services.count(),
        'pending_bookings': pending_bookings_count,
        'confirmed_bookings': confirmed_bookings_count,
        'cancelled_bookings': cancelled_bookings_count,
        'completed_bookings': completed_bookings_count,
        'total_bookings': all_bookings.count(),
        'total_revenue': total_revenue,
        'monthly_revenue': monthly_revenue,
        'todays_bookings': todays_bookings,
        'monthly_bookings': monthly_bookings,
    }
    
    return render(request, "DecoratorPages/DecoratorDashboard.html", context)

# ADD DECORATION SERVICE
@login_required
def AddDecorationService(request):
    error = ""
    if request.method == 'POST':
        try:
            name = request.POST['service_name']
            desc = request.POST['description']
            price = request.POST['base_price']
            city = request.POST['city']
            area = request.POST['area']
            service_type = request.POST['service_type']
            featured_image = request.FILES['featured_image']
            capacity = request.POST['capacity']
            themes = request.POST['themes_available']
            materials = request.POST['materials_used']
            setup_time = request.POST['setup_time_hours']
            contact_phone = request.POST['contact_phone']
            contact_email = request.POST['contact_email']

            
            user = request.user
            decorator = DecoratorOwner.objects.get(user=user)
            
            service = DecorationService.objects.create(
                owner=decorator,
                service_name=name,
                description=desc,
                base_price=price,
                city=city,
                area=area,
                service_type=service_type,
                featured_image=featured_image,
                capacity=capacity,
                themes_available=themes,
                contact_phone=contact_phone,
                contact_email=contact_email,

                materials_used=materials,
                setup_time_hours=setup_time,
                service_status="Available"
            )
           
            if 'additional_images' in request.FILES:
                additional_images = request.FILES.getlist('additional_images')
                for image in additional_images:
                    DecorationImage.objects.create(service=service, image=image)
               
            error = "no"
        except Exception as e:
            error = str(e)
    
    context = {'error': error}
    return render(request, 'DecoratorPages/AddDecorationService.html', context)

# EDIT DECORATION SERVICE
@login_required
def EditDecorationService(request, service_id):
    service = get_object_or_404(DecorationService, id=service_id)
    decorator = DecoratorOwner.objects.get(user=request.user)
    
    # Check if this service belongs to the logged-in decorator
    if service.owner != decorator:
        messages.error(request, "You don't have permission to edit this service")
        return redirect('decorator_dashboard')
    
    error = ""
    if request.method == 'POST':
        try:
            service.service_name = request.POST['service_name']
            service.description = request.POST['description']
            service.base_price = request.POST['base_price']
            service.city = request.POST['city']
            service.area = request.POST['area']
            service.service_type = request.POST['service_type']
            if 'featured_image' in request.FILES:
                service.featured_image = request.FILES['featured_image']
            service.capacity = request.POST['capacity']
            service.themes_available = request.POST['themes_available']
            service.materials_used = request.POST['materials_used']
            service.setup_time_hours = request.POST['setup_time_hours']
            service.contact_phone = request.POST['contact_phone']
            service.contact_email = request.POST['contact_email']


            service.service_status = request.POST['service_status']
            
            service.save()
            
            if 'additional_images' in request.FILES:
                additional_images = request.FILES.getlist('additional_images')
                for image in additional_images:
                    DecorationImage.objects.create(service=service, image=image)
            
            error = "no"
            messages.success(request, "Service updated successfully")
        except Exception as e:
            error = str(e)
            messages.error(request, f"Error updating service: {error}")
    
    context = {
        'service': service,
        'error': error,
        'images': DecorationImage.objects.filter(service=service)
    }
    return render(request, 'DecoratorPages/EditDecorationService.html', context)

# DELETE DECORATION SERVICE
@login_required
def DeleteDecorationService(request, service_id):
    service = get_object_or_404(DecorationService, id=service_id)
    decorator = DecoratorOwner.objects.get(user=request.user)
    
    # Check if this service belongs to the logged-in decorator
    if service.owner != decorator:
        messages.error(request, "You don't have permission to delete this service")
        return redirect('decorators:decorator_dashboard')
    
    service.delete()
    messages.success(request, "Service deleted successfully")
    return redirect('decorators:decorator_dashboard')

# MANAGE DECORATION BOOKINGS
@login_required(login_url='decoratorlogin')
def ManageDecorationBookings(request):
    user = request.user
    decorator = DecoratorOwner.objects.get(user=user)
    services = DecorationService.objects.filter(owner=decorator)
    service_ids = services.values_list('id', flat=True)
    
    service_id = request.GET.get('service')
    status = request.GET.get('status')
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    
    bookings = DecorationBooking.objects.filter(service_id__in=service_ids).order_by('-booking_date')
    
    if service_id:
        bookings = bookings.filter(service_id=service_id)
    
    if status:
        bookings = bookings.filter(booking_status=status)
    
    if date_from:
        bookings = bookings.filter(booking_date__gte=date_from)
    
    if date_to:
        bookings = bookings.filter(booking_date__lte=date_to)
    
    context = {
        'bookings': bookings,
        'services': services,
        'selected_service': service_id,
        'selected_status': status
    }
    return render(request, 'DecoratorPages/ManageDecorationBookings.html', context)

# UPDATE DECORATION BOOKING STATUS
@login_required
def UpdateDecorationBookingStatus(request, booking_id):
    booking = get_object_or_404(DecorationBooking, id=booking_id)
    decorator = DecoratorOwner.objects.get(user=request.user)
    
    # Check if this booking belongs to the logged-in decorator
    if booking.service.owner != decorator:
        messages.error(request, "You don't have permission to update this booking")
        return redirect('manage_decoration_bookings')
    
    if request.method == 'POST':
        booking_status = request.POST.get('booking_status')
        payment_status = request.POST.get('payment_status')
        
        if booking_status:
            booking.booking_status = booking_status
        
        if payment_status:
            booking.payment_status = payment_status
            
        booking.save()
        messages.success(request, "Booking status updated successfully")
        
    return redirect('decorators:manage_decoration_bookings')


from django.http import HttpResponse
from django.template.loader import get_template
from xhtml2pdf import pisa
from .models import DecorationBooking  # adjust import based on your structure

def download_booking_pdf(request, booking_id):
    booking = DecorationBooking.objects.get(id=booking_id)
    template_path = 'pdf_templates/booking_invoice.html'
    context = {'booking': booking}

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="Booking_{booking.id}_Invoice.pdf"'

    template = get_template(template_path)
    html = template.render(context)
    pisa_status = pisa.CreatePDF(html, dest=response)

    if pisa_status.err:
        return HttpResponse('We had some errors <pre>' + html + '</pre>')
    return response
