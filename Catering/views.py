from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.utils import timezone
from django.db.models import Sum, Q
from datetime import datetime, date
import json
from django.core.serializers.json import DjangoJSONEncoder
from xhtml2pdf import pisa
from django.http import HttpResponse
from django.template.loader import get_template
from datetime import timedelta
from django.db.models import Count


from .models import CatererOwner, CateringService, CateringMenu, MenuItem, CateringImage, CateringBooking, CuisineType


# CATERER DASHBOARD
@login_required
def CatererDashboard(request):
    user = request.user
    caterer = CatererOwner.objects.get(user=user)
    services = CateringService.objects.filter(owner=caterer)
    
    service_ids = services.values_list('id', flat=True)
    all_bookings = CateringBooking.objects.filter(service_id__in=service_ids).order_by('-booking_date')
    
    # Booking status counts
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
    
    # Date-based counts
    today = timezone.now().date()
    todays_bookings = all_bookings.filter(booking_date=today).count()
    current_month = timezone.now().month
    current_year = timezone.now().year
    monthly_bookings = all_bookings.filter(
        booking_date__month=current_month,
        booking_date__year=current_year
    ).count()
    
    # Chart data - last 6 months
    months = []
    booking_counts = []
    revenue_data = []
    
    for i in range(5, -1, -1):
        month = timezone.now().date() - timedelta(days=30*i)
        month_start = month.replace(day=1)
        month_end = (month_start + timedelta(days=32)).replace(day=1) - timedelta(days=1)
        
        month_name = month.strftime("%b %Y")
        months.append(month_name)
        
        # Get bookings count for the month
        bookings = all_bookings.filter(
            booking_date__gte=month_start,
            booking_date__lte=month_end
        ).count()
        booking_counts.append(bookings)
        
        # Get revenue for the month
        revenue = all_bookings.filter(
            booking_date__gte=month_start,
            booking_date__lte=month_end,
            payment_status="Paid"
        ).aggregate(Sum('total_amount'))['total_amount__sum'] or 0
        revenue_data.append(revenue)
    
    # Top services by bookings
    top_services = services.annotate(
        booking_count=Count('cateringbooking')
    ).order_by('-booking_count')[:5]
    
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
        'monthly_booking_data': booking_counts,
        'monthly_revenue_data': revenue_data,
        'month_labels': months,
        'top_services': top_services,
    }
    
    return render(request, "CatererPages/CatererDashboard.html", context)

# ADD CATERING SERVICE
@login_required
def AddCateringService(request):
    error = ""
    cuisine_types = CuisineType.objects.all()
    
    if request.method == 'POST':
        try:
            name = request.POST['service_name']
            desc = request.POST['description']
            price = request.POST['base_price_per_person']
            city = request.POST['city']
            area = request.POST['area']
            service_type = request.POST['service_type']
            featured_image = request.FILES['featured_image']
            min_guests = request.POST['min_guests']
            max_guests = request.POST['max_guests']
            setup_time = request.POST['setup_time_hours']
            contact_phone = request.POST['contact_phone']
            contact_email = request.POST['contact_email']
            selected_cuisines = request.POST.getlist('cuisine_types')
            vegetarian = 'vegetarian_available' in request.POST
            vegan = 'vegan_available' in request.POST
            gluten_free = 'gluten_free_available' in request.POST

            user = request.user
            caterer = CatererOwner.objects.get(user=user)
            
            service = CateringService.objects.create(
                owner=caterer,
                service_name=name,
                description=desc,
                base_price_per_person=price,
                city=city,
                area=area,
                service_type=service_type,
                featured_image=featured_image,
                min_guests=min_guests,
                max_guests=max_guests,
                setup_time_hours=setup_time,
                contact_phone=contact_phone,
                contact_email=contact_email,
                vegetarian_available=vegetarian,
                vegan_available=vegan,
                gluten_free_available=gluten_free,
                service_status="Available"
            )
            
            # Add selected cuisine types
            for cuisine_id in selected_cuisines:
                cuisine = CuisineType.objects.get(id=cuisine_id)
                service.cuisine_types.add(cuisine)
           
            if 'additional_images' in request.FILES:
                additional_images = request.FILES.getlist('additional_images')
                for image in additional_images:
                    CateringImage.objects.create(service=service, image=image)
               
            error = "no"
        except Exception as e:
            error = str(e)
    
    context = {
        'error': error,
        'cuisine_types': cuisine_types,
        'service_types': dict(CateringService.SERVICE_TYPES)
    }
    return render(request, 'CatererPages/AddCateringService.html', context)

# ADD CATERING MENU
@login_required
def AddCateringMenu(request, service_id):
    service = get_object_or_404(CateringService, id=service_id)
    caterer = CatererOwner.objects.get(user=request.user)
    
    # Check if this service belongs to the logged-in caterer
    if service.owner != caterer:
        messages.error(request, "You don't have permission to add menus to this service")
        return redirect('caterer_dashboard')
    
    error = ""
    if request.method == 'POST':
        try:
            menu_name = request.POST['menu_name']
            description = request.POST['description']
            price = request.POST['price_per_person']
            vegetarian = 'is_vegetarian' in request.POST
            vegan = 'is_vegan' in request.POST
            gluten_free = 'is_gluten_free' in request.POST
            
            menu = CateringMenu.objects.create(
                service=service,
                menu_name=menu_name,
                description=description,
                price_per_person=price,
                is_vegetarian=vegetarian,
                is_vegan=vegan,
                is_gluten_free=gluten_free
            )
            
            # Process menu items
            item_names = request.POST.getlist('item_name[]')
            item_descriptions = request.POST.getlist('item_description[]')
            item_vegetarian = request.POST.getlist('item_vegetarian[]')
            item_vegan = request.POST.getlist('item_vegan[]')
            item_gluten_free = request.POST.getlist('item_gluten_free[]')
            
            for i in range(len(item_names)):
                MenuItem.objects.create(
                    menu=menu,
                    item_name=item_names[i],
                    description=item_descriptions[i] if i < len(item_descriptions) else '',
                    is_vegetarian=item_vegetarian[i] == 'true' if i < len(item_vegetarian) else False,
                    is_vegan=item_vegan[i] == 'true' if i < len(item_vegan) else False,
                    is_gluten_free=item_gluten_free[i] == 'true' if i < len(item_gluten_free) else False
                )
            
            error = "no"
            messages.success(request, "Menu added successfully")
            return redirect('edit_catering_service', service_id=service.id)
        except Exception as e:
            error = str(e)
            messages.error(request, f"Error adding menu: {error}")
    
    context = {
        'service': service,
        'error': error
    }
    return render(request, 'CatererPages/AddCateringMenu.html', context)

# EDIT CATERING SERVICE
@login_required
def EditCateringService(request, service_id):
    service = get_object_or_404(CateringService, id=service_id)
    caterer = CatererOwner.objects.get(user=request.user)
    cuisine_types = CuisineType.objects.all()
    
    # Check if this service belongs to the logged-in caterer
    if service.owner != caterer:
        messages.error(request, "You don't have permission to edit this service")
        return redirect('caterer_dashboard')
    
    error = ""
    if request.method == 'POST':
        try:
            service.service_name = request.POST['service_name']
            service.description = request.POST['description']
            service.base_price_per_person = request.POST['base_price_per_person']
            service.city = request.POST['city']
            service.area = request.POST['area']
            service.service_type = request.POST['service_type']
            if 'featured_image' in request.FILES:
                service.featured_image = request.FILES['featured_image']
            service.min_guests = request.POST['min_guests']
            service.max_guests = request.POST['max_guests']
            service.setup_time_hours = request.POST['setup_time_hours']
            service.contact_phone = request.POST['contact_phone']
            service.contact_email = request.POST['contact_email']
            service.vegetarian_available = 'vegetarian_available' in request.POST
            service.vegan_available = 'vegan_available' in request.POST
            service.gluten_free_available = 'gluten_free_available' in request.POST
            service.service_status = request.POST['service_status']
            
            # Update cuisine types
            selected_cuisines = request.POST.getlist('cuisine_types')
            service.cuisine_types.clear()
            for cuisine_id in selected_cuisines:
                cuisine = CuisineType.objects.get(id=cuisine_id)
                service.cuisine_types.add(cuisine)
            
            service.save()
            
            if 'additional_images' in request.FILES:
                additional_images = request.FILES.getlist('additional_images')
                for image in additional_images:
                    CateringImage.objects.create(service=service, image=image)
            
            error = "no"
            messages.success(request, "Service updated successfully")
        except Exception as e:
            error = str(e)
            messages.error(request, f"Error updating service: {error}")
    
    context = {
        'service': service,
        'error': error,
        'images': CateringImage.objects.filter(service=service),
        'menus': CateringMenu.objects.filter(service=service),
        'cuisine_types': cuisine_types,
        'selected_cuisines': [c.id for c in service.cuisine_types.all()],
        'service_types': dict(CateringService.SERVICE_TYPES)
    }
    return render(request, 'CatererPages/EditCateringService.html', context)

# EDIT CATERING MENU
@login_required
def EditCateringMenu(request, menu_id):
    menu = get_object_or_404(CateringMenu, id=menu_id)
    caterer = CatererOwner.objects.get(user=request.user)
    
    # Check if this menu belongs to the logged-in caterer
    if menu.service.owner != caterer:
        messages.error(request, "You don't have permission to edit this menu")
        return redirect('caterer_dashboard')
    
    error = ""
    if request.method == 'POST':
        try:
            menu.menu_name = request.POST['menu_name']
            menu.description = request.POST['description']
            menu.price_per_person = request.POST['price_per_person']
            menu.is_vegetarian = 'is_vegetarian' in request.POST
            menu.is_vegan = 'is_vegan' in request.POST
            menu.is_gluten_free = 'is_gluten_free' in request.POST
            menu.save()
            
            # Delete existing items and add new ones
            menu.items.all().delete()
            
            # Process menu items
            item_names = request.POST.getlist('item_name[]')
            item_descriptions = request.POST.getlist('item_description[]')
            item_vegetarian = request.POST.getlist('item_vegetarian[]')
            item_vegan = request.POST.getlist('item_vegan[]')
            item_gluten_free = request.POST.getlist('item_gluten_free[]')
            
            for i in range(len(item_names)):
                MenuItem.objects.create(
                    menu=menu,
                    item_name=item_names[i],
                    description=item_descriptions[i] if i < len(item_descriptions) else '',
                    is_vegetarian=item_vegetarian[i] == 'true' if i < len(item_vegetarian) else False,
                    is_vegan=item_vegan[i] == 'true' if i < len(item_vegan) else False,
                    is_gluten_free=item_gluten_free[i] == 'true' if i < len(item_gluten_free) else False
                )
            
            error = "no"
            messages.success(request, "Menu updated successfully")
            return redirect('edit_catering_service', service_id=menu.service.id)
        except Exception as e:
            error = str(e)
            messages.error(request, f"Error updating menu: {error}")
    
    context = {
        'menu': menu,
        'items': menu.items.all(),
        'error': error
    }
    return render(request, 'CatererPages/EditCateringMenu.html', context)

# DELETE CATERING SERVICE
@login_required
def DeleteCateringService(request, service_id):
    service = get_object_or_404(CateringService, id=service_id)
    caterer = CatererOwner.objects.get(user=request.user)
    
    # Check if this service belongs to the logged-in caterer
    if service.owner != caterer:
        messages.error(request, "You don't have permission to delete this service")
        return redirect('caterer_dashboard')
    
    service.delete()
    messages.success(request, "Service deleted successfully")
    return redirect('caterer_dashboard')

# DELETE CATERING MENU
@login_required
def DeleteCateringMenu(request, menu_id):
    menu = get_object_or_404(CateringMenu, id=menu_id)
    caterer = CatererOwner.objects.get(user=request.user)
    service_id = menu.service.id
    
    # Check if this menu belongs to the logged-in caterer
    if menu.service.owner != caterer:
        messages.error(request, "You don't have permission to delete this menu")
        return redirect('caterer_dashboard')
    
    menu.delete()
    messages.success(request, "Menu deleted successfully")
    return redirect('edit_catering_service', service_id=service_id)

# MANAGE CATERING BOOKINGS
@login_required
def ManageCateringBookings(request):
    user = request.user
    caterer = CatererOwner.objects.get(user=user)
    services = CateringService.objects.filter(owner=caterer)
    service_ids = services.values_list('id', flat=True)
    
    service_id = request.GET.get('service')
    status = request.GET.get('status')
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    
    bookings = CateringBooking.objects.filter(service_id__in=service_ids).order_by('-booking_date')
    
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
    return render(request, 'CatererPages/ManageCateringBookings.html', context)

# UPDATE CATERING BOOKING STATUS
@login_required
def UpdateCateringBookingStatus(request, booking_id):
    booking = get_object_or_404(CateringBooking, id=booking_id)
    caterer = CatererOwner.objects.get(user=request.user)
    
    # Check if this booking belongs to the logged-in caterer
    if booking.service.owner != caterer:
        messages.error(request, "You don't have permission to update this booking")
        return redirect('manage_catering_bookings')
    
    if request.method == 'POST':
        booking_status = request.POST.get('booking_status')
        payment_status = request.POST.get('payment_status')
        
        if booking_status:
            booking.booking_status = booking_status
        
        if payment_status:
            booking.payment_status = payment_status
            
        booking.save()
        messages.success(request, "Booking status updated successfully")
        
    return redirect('manage_catering_bookings')

# CATERING BOOKING INVOICE
def download_catering_booking_pdf(request, booking_id):
    booking = CateringBooking.objects.get(id=booking_id)
    template_path = 'pdf_templates/catering_booking_invoice.html'
    context = {'booking': booking}

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="Catering_Booking_{booking.id}_Invoice.pdf"'

    template = get_template(template_path)
    html = template.render(context)
    pisa_status = pisa.CreatePDF(html, dest=response)

    if pisa_status.err:
        return HttpResponse('We had some errors <pre>' + html + '</pre>')
    return response