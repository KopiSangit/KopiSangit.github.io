# Shared settings for Litestream. Sourced by start-dashboard.sh and load-content.sh.
#
# Litestream is switched on when the photos are in S3 (MEDIA_S3_BUCKET is set)
# and no Postgres DATABASE_URL is set. It reuses the MEDIA_S3_* bucket, region
# and keys, so each place that runs it needs one set of AWS keys, not two.

export SQLITE_PATH="${SQLITE_PATH:-$(pwd)/db.sqlite3}"
export LITESTREAM_BUCKET="${LITESTREAM_BUCKET:-${MEDIA_S3_BUCKET:-}}"
export LITESTREAM_PATH="${LITESTREAM_PATH:-db}"
export LITESTREAM_REGION="${LITESTREAM_REGION:-${MEDIA_S3_REGION:-}}"
export LITESTREAM_ENDPOINT="${LITESTREAM_ENDPOINT:-${MEDIA_S3_ENDPOINT:-}}"
export LITESTREAM_FORCE_PATH_STYLE="${LITESTREAM_FORCE_PATH_STYLE:-false}"
# Litestream reads the standard AWS variable names. The MEDIA_S3_* keys win.
export AWS_ACCESS_KEY_ID="${MEDIA_S3_ACCESS_KEY:-${AWS_ACCESS_KEY_ID:-}}"
export AWS_SECRET_ACCESS_KEY="${MEDIA_S3_SECRET_KEY:-${AWS_SECRET_ACCESS_KEY:-}}"

litestream_enabled() {
    [ -n "$LITESTREAM_BUCKET" ] && [ -z "${DATABASE_URL:-}" ]
}

# Download Litestream if it isn't installed (the Docker image already has it).
LITESTREAM_VERSION="${LITESTREAM_VERSION:-0.5.13}"
install_litestream() {
    command -v litestream >/dev/null 2>&1 && return 0
    local dir="${LITESTREAM_BIN_DIR:-$HOME/.local/bin}"
    mkdir -p "$dir"
    curl -fsSL "https://github.com/benbjohnson/litestream/releases/download/v${LITESTREAM_VERSION}/litestream-${LITESTREAM_VERSION}-linux-x86_64.tar.gz" \
        | tar -xz -C "$dir" litestream
    export PATH="$dir:$PATH"
}
