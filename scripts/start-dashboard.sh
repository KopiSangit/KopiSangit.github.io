#!/usr/bin/env bash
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
    exec litestream replicate -config litestream.yml -exec "$server"
else
    exec $server
fi
