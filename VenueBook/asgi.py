"""
ASGI config for VenueBook project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.1/howto/deployment/asgi/
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'VenueBook.settings')

application = get_asgi_application()

# Email settings
ADMIN_EMAIL = 'amalmanoj396@gmail.com'  # Admin email for notifications
EMAIL_VERIFICATION_EXPIRE_DAYS = 1  # 1 day for email verification