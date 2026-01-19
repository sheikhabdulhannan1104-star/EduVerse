#!/bin/bash
# Don't exit on error for non-critical commands
set +e

echo "=== EDUVERSE STARTUP SCRIPT ==="
echo "Current directory: $(pwd)"
echo "Python path: $(which python)"

echo "=== CHECKING ENVIRONMENT ==="
echo "RUN_IMPORT: '$RUN_IMPORT'"
echo "PORT: '$PORT'"

# Check if PORT is set (Railway provides this dynamically)
if [ -z "$PORT" ]; then
    echo "WARNING: PORT environment variable is not set. Defaulting to 8080"
    export PORT=8080
else
    echo "Using Railway-provided PORT: $PORT"
fi

# Critical: Migrations must succeed
echo "=== RUNNING MIGRATIONS ==="
python manage.py migrate --noinput
if [ $? -ne 0 ]; then
    echo "ERROR: Migrations failed!"
    exit 1
fi
echo "Migrations completed successfully"

# Critical: Static files collection
echo "=== COLLECTING STATIC FILES ==="
python manage.py collectstatic --noinput --clear
if [ $? -ne 0 ]; then
    echo "WARNING: Static files collection had issues, but continuing..."
fi
echo "Static files collection completed"

# Non-critical: Data import (optional)
echo "=== IMPORTING DATA ==="
python manage.py import_local_data 2>&1 || echo "INFO: Data import skipped or failed (this is OK if file doesn't exist)"
echo "Data import step completed"

# Non-critical: Add dummy data (optional, controlled by ADD_DUMMY_DATA env var)
if [ "$ADD_DUMMY_DATA" = "true" ]; then
    echo "=== ADDING DUMMY DATA ==="
    python manage.py add_dummy_data 2>&1 || echo "INFO: Dummy data addition skipped or failed"
    echo "Dummy data step completed"
fi

# Non-critical: Database connection test
echo "=== TESTING DATABASE CONNECTION ==="
python manage.py shell -c "from App.models import UserProfile; print('Database connection OK, UserProfile count:', UserProfile.objects.count())" 2>&1 || echo "WARNING: Database connection test failed, but continuing..."

# Non-critical: Django setup test
echo "=== TESTING DJANGO SETUP ==="
python -c "import os; os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Avatar.settings'); import django; django.setup(); print('Django setup OK')" 2>&1 || echo "WARNING: Django setup test failed, but continuing..."

# Critical: Start Gunicorn (this must succeed)
echo "=== STARTING GUNICORN ==="
echo "Binding to 0.0.0.0:$PORT"
echo "Starting Gunicorn with Railway-optimized configuration..."

# Ensure PORT is set (Railway provides this)
PORT=${PORT:-8080}
echo "Final PORT value: $PORT"

# Use simple, reliable Gunicorn configuration for Railway
# All output goes to stdout so Railway shows it correctly (not as errors)
exec gunicorn Avatar.wsgi:application \
    --bind 0.0.0.0:$PORT \
    --workers 1 \
    --threads 4 \
    --worker-class gthread \
    --timeout 60 \
    --keep-alive 5 \
    --log-level info \
    --access-logfile - \
    --error-logfile - \
    --capture-output \
    --enable-stdio-inheritance
