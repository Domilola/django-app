#!/bin/bash
set -e

# If custom command is passed (e.g. docker-compose run --rm web python manage.py makemigrations)
if [ "$1" = "python" ] || [ "$1" = "manage.py" ]; then
    exec "$@"
fi

if [ "$DEBUG" = "1" ]; then
    echo "Running in development mode..."
    python manage.py migrate --noinput
    python manage.py runserver 0.0.0.0:8000
else
    echo "Running in production mode..."
    python manage.py collectstatic --noinput
    gunicorn bookstore.wsgi:application --bind 0.0.0.0:8000
fi
