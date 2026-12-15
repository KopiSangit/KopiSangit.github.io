#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
source scripts/litestream-env.sh

if [ -n "${DATABASE_URL:-}" ]; then
    echo "Using the Postgres database in DATABASE_URL."
    python manage.py migrate --noinput
    exit 0
fi

rm -f "$SQLITE_PATH" "$SQLITE_PATH-wal" "$SQLITE_PATH-shm"

if litestream_enabled; then
    install_litestream
    echo "Restoring the dashboard's database from s3://$LITESTREAM_BUCKET/$LITESTREAM_PATH ..."
    litestream restore -config litestream.yml -if-replica-exists "$SQLITE_PATH"
fi

if [ -f "$SQLITE_PATH" ]; then
    echo "Building from the dashboard's database."
    python manage.py migrate --noinput
    if [ -n "${GITHUB_ENV:-}" ]; then
        echo "CONTENT_SOURCE=s3" >> "$GITHUB_ENV"
    fi
else
    echo "Building from content/content.json."
    python manage.py migrate --noinput
    python manage.py loaddata content/content.json
fi
