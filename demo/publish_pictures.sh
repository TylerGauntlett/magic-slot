#!/usr/bin/env bash
# Publish blueprint pictures to the `blueprint-pictures` branch (T-0083). Used only by the `demo` workflow.
#
#   demo/publish_pictures.sh DEST SRC_DIR [SRC_DIR ...]
#
# Copies the files of each SRC_DIR into DEST/<basename of SRC_DIR>/ (or straight into DEST when one SRC_DIR is
# given with a trailing slash), commits and pushes. The branch holds pictures only and has no history in common with
# main, so nothing here can touch main. Retries when another run pushed first. Needs GITHUB_TOKEN and GITHUB_REPOSITORY.
#
# Layout of the branch:
#   main/preview-closed.png, main/preview-xray.png, main/commit.txt   what README.md shows; rewritten on every push to main
#   pr/<number>/<sha>/before/*.png, .../after/*.png                   one pull request run's before and after
set -euo pipefail
dest=$1; shift
branch=blueprint-pictures
url="https://x-access-token:${GITHUB_TOKEN}@github.com/${GITHUB_REPOSITORY}.git"
work=$(mktemp -d)
for attempt in 1 2 3 4 5; do
  rm -rf "$work/repo"
  if git clone -q --depth 1 --branch "$branch" "$url" "$work/repo" 2>/dev/null; then :; else
    git init -q -b "$branch" "$work/repo"
    git -C "$work/repo" remote add origin "$url"
    printf '# blueprint-pictures\n\nPictures rendered by the `demo` workflow (T-0083, `demo/publish_pictures.sh`). Not code; do not merge into main.\n' > "$work/repo/README.md"
  fi
  mkdir -p "$work/repo/$dest"
  for src in "$@"; do
    if [[ $# -eq 1 && $src == */ ]]; then cp -r "$src". "$work/repo/$dest/"; else mkdir -p "$work/repo/$dest/$(basename "$src")"; cp -r "$src"/. "$work/repo/$dest/$(basename "$src")/"; fi
  done
  cd "$work/repo"
  git add -A
  if git diff --cached --quiet; then echo "publish: nothing new under $dest"; exit 0; fi
  git -c user.name="github-actions[bot]" -c user.email="41898282+github-actions[bot]@users.noreply.github.com" \
    commit -q -m "Blueprint pictures: $dest"
  if git push -q origin "HEAD:$branch"; then echo "publish: pushed $dest to $branch"; exit 0; fi
  cd - >/dev/null
  echo "publish: push refused (attempt $attempt), another run pushed first; retrying"
  sleep $((attempt * 3))
done
echo "publish: gave up after 5 attempts" >&2
exit 1
