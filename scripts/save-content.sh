#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

python manage.py export_content

find dist/media -type f | while read -r file; do
    target="media/${file#dist/media/}"
    [ "$target" = "media/share.jpg" ] && continue
    if [ ! -e "$target" ]; then
        mkdir -p "$(dirname "$target")"
        cp "$file" "$target"
        echo "  new photo $target"
    fi
done

git add content/content.json media
if git diff --cached --quiet; then
    echo "content/content.json is already up to date."
    exit 0
fi

git -c user.name="github-actions[bot]" -c user.email="41898282+github-actions[bot]@users.noreply.github.com" \
    commit -q -m "content: save dashboard content to repo [skip render]"

for attempt in 1 2 3; do
    if git push -q origin HEAD:main; then
        echo "Saved the dashboard content to main."
        exit 0
    fi
    git fetch -q --depth=20 origin main
    git rebase -q origin/main
done
echo "Could not push the content backup after 3 tries."
exit 1
