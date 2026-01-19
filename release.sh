#!/bin/bash
# Railway release script - runs migrations and collects static files
python manage.py migrate --noinput
python manage.py collectstatic --noinput
