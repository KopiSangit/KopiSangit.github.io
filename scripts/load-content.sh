#!/usr/bin/env bash
# Gets the site content into the database before the GitHub Actions build.
#
#   AWS mode   (MEDIA_S3_BUCKET set): restore the dashboard's database from S3.
#              If the dashboard has never run, there's no backup yet, so it
#              falls back to content/content.json.
#   Local mode (nothing set):         load content/content.json from the repo.
#   Postgres   (DATABASE_URL set):    the content is already in that database.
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
else
    echo "Building from content/content.json."
    python manage.py migrate --noinput
    python manage.py loaddata content/content.json
fi
