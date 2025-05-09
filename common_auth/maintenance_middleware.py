# common_auth/maintenance_middleware.py
import os
from django.shortcuts import render
from django.conf import settings

def check_maintenance_mode():
    """Check if maintenance mode is enabled by looking for a specific file"""
    maintenance_file = getattr(settings, 'MAINTENANCE_MODE_FILE', 'maintenance.flag')
    return os.path.exists(maintenance_file)

class MaintenanceMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Skip check for maintenance page and static files
        if request.path == '/maintenance/' or request.path.startswith('/static/'):
            return self.get_response(request)
            
        # Check if maintenance mode is enabled
        if check_maintenance_mode():
            # Show maintenance page
            return render(request, 'maintenance.html')
            
        # Continue with normal processing
        return self.get_response(request)