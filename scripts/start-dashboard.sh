#!/usr/bin/env bash
# Starts the hosted dashboard (Render runs this; see Dockerfile and render.yaml).
#
#   1. Restore the database from S3 (Render's disk is empty after every restart).
#   2. First run only: load content/content.json and create the admin login.
#   3. Copy the photos in media/ into S3 if they aren't there yet.
#   4. Start the web server, with Litestream copying every change back to S3.
set -euo pipefail
cd "$(dirname "$0")/.."
source scripts/litestream-env.sh

mkdir -p "$(dirname "$SQLITE_PATH")"

if litestream_enabled; then
    install_litestream
    echo "Restoring the database from s3://$LITESTREAM_BUCKET/$LITESTREAM_PATH ..."
    litestream restore -config litestream.yml -if-db-not-exists -if-replica-exists "$SQLITE_PATH"
else
    echo "Litestream is off (no MEDIA_S3_BUCKET, or DATABASE_URL is set)."
fi

first_run=false
if [ -z "${DATABASE_URL:-}" ] && [ ! -f "$SQLITE_PATH" ]; then
    first_run=true
fi

python manage.py migrate --noinput

if [ "$first_run" = true ]; then
    echo "First run: loading content/content.json"
    python manage.py loaddata content/content.json
    if [ -n "${DJANGO_SUPERUSER_USERNAME:-}" ] && [ -n "${DJANGO_SUPERUSER_PASSWORD:-}" ]; then
        python manage.py createsuperuser --noinput --email "${DJANGO_SUPERUSER_EMAIL:-admin@example.com}" \
            || echo "Admin user not created (it may already exist)."
    else
        echo "No DJANGO_SUPERUSER_USERNAME/PASSWORD set, so no admin login was created."
    fi
fi

if [ -n "${MEDIA_S3_BUCKET:-}" ]; then
    python manage.py upload_media
fi

port="${PORT:-8000}"
server="gunicorn kopisangit.wsgi --bind 0.0.0.0:$port --workers 2 --timeout 60"
if litestream_enabled; then
    # Litestream runs the web server and keeps replicating until it stops.
    exec litestream replicate -config litestream.yml -exec "$server"
else
    exec $server
fi
