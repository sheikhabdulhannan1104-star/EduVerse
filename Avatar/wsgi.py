"""
WSGI config for Avatar project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.1/howto/deployment/wsgi/
"""

import os
import sys

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Avatar.settings')

try:
    application = get_wsgi_application()
except Exception as e:
    # Log the error to stderr so it appears in Railway logs
    print(f"ERROR: Failed to load WSGI application: {e}", file=sys.stderr)
    import traceback
    traceback.print_exc(file=sys.stderr)
    raise
