#!/bin/sh
# Starts everything for the live site in one container, because the free plan
# has no background workers. Locally docker-compose.yml runs them separately.
set -e

# The free plan has no shell, so migrations run on every start.
python manage.py migrate --noinput

celery -A config worker --beat --schedule=/tmp/celerybeat-schedule --concurrency=1 --loglevel=info &

# "Check now" can take many seconds. With threads other requests do not wait for it.
exec gunicorn config.wsgi:application --bind "0.0.0.0:$PORT" --workers 1 --threads 4 --timeout 60
