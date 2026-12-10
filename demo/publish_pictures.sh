#!/usr/bin/env bash
# Publish blueprint pictures to the `blueprint-pictures` branch (T-0083), and prune it (T-0132). Used only by the
# `demo` workflow, and only in a step that is given the write token (never in a job that runs pull-request code,
# installs packages or starts a browser; what it publishes has been bounded by `demo/diff.py` first, T-0148).
#
#   demo/publish_pictures.sh DEST SRC_DIR [SRC_DIR ...]
#       Copies the files of each SRC_DIR into DEST/<basename of SRC_DIR>/ (or straight into DEST when one SRC_DIR is
#       given with a trailing slash), commits and pushes.
#   demo/publish_pictures.sh --prune OPEN_PR_NUMBER [...]
#       Deletes every pr/<n>/ folder whose <n> is not in the list (the caller passes the open pull requests), keeps
#       main/ and everything else, and replaces the branch with one commit of what is left (so deleted pictures stop
#       taking space). The push names the commit it replaces, so a picture published meanwhile is never lost: the
#       prune starts again instead. An empty list prunes nothing (T-0148): it is far more likely a failed listing than
#       a repository with no open pull request, and pruning on it would delete every open pull request's pictures.
#
# The branch holds pictures only and has no history in common with main, so nothing here can touch main. Retries when
# another run pushed first. Needs GITHUB_TOKEN and GITHUB_REPOSITORY, or PICTURES_REMOTE (any git URL; tests use a
# local bare repository).
#
# Layout of the branch:
#   main/preview-closed.png, main/preview-xray.png, main/commit.txt   what README.md shows; rewritten on every push to main
#   pr/<number>/<sha>/before/*.png, .../after/*.png                   one pull request run's before and after
set -euo pipefail
branch=blueprint-pictures
url=${PICTURES_REMOTE:-"https://x-access-token:${GITHUB_TOKEN}@github.com/${GITHUB_REPOSITORY}.git"}
work=$(mktemp -d)
here=$PWD
bot=(-c user.name="github-actions[bot]" -c user.email="41898282+github-actions[bot]@users.noreply.github.com")

prune() {
  local -A keep=()
  local n kept="$*"
  if [[ $# -eq 0 ]]; then echo "prune: no open pull request listed; nothing pruned"; exit 0; fi
  for n in "$@"; do
    [[ $n =~ ^[0-9]+$ ]] || { echo "prune: '$n' is not a pull request number" >&2; exit 2; }
    keep[$n]=1
  done
  for attempt in 1 2 3 4 5; do
    rm -rf "$work/repo"
    if ! git clone -q --depth 1 --branch "$branch" "$url" "$work/repo" 2>/dev/null; then
      echo "prune: no $branch branch; nothing to do"; exit 0
    fi
    cd "$work/repo"
    local old removed=()
    old=$(git rev-parse HEAD)
    if [[ -d pr ]]; then
      for d in pr/*/; do
        n=$(basename "$d")
        if [[ -z ${keep[$n]:-} ]]; then git rm -rq "pr/$n"; removed+=("$n"); fi
      done
    fi
    echo "prune: removing pr/ folders of ${removed[*]:-no pull request}; keeping ${kept:-none}"
    # One commit holding today's tree, replacing the branch's history.
    git checkout -q --orphan squashed
    git "${bot[@]}" commit -q --allow-empty -m "Blueprint pictures, pruned $(date -u +%F): open pull requests ${kept:-none}"
    if git push -q --force-with-lease="$branch:$old" origin "HEAD:$branch"; then
      echo "prune: $branch is now one commit"; exit 0
    fi
    cd "$here"
    echo "prune: $branch moved while pruning (attempt $attempt); starting again"
    sleep $((attempt * 3))
  done
  echo "prune: gave up after 5 attempts" >&2
  exit 1
}

if [[ ${1:-} == --prune ]]; then shift; prune "$@"; fi

dest=$1; shift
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
  git "${bot[@]}" commit -q -m "Blueprint pictures: $dest"
  if git push -q origin "HEAD:$branch"; then echo "publish: pushed $dest to $branch"; exit 0; fi
  cd "$here"
  echo "publish: push refused (attempt $attempt), another run pushed first; retrying"
  sleep $((attempt * 3))
done
echo "publish: gave up after 5 attempts" >&2
exit 1
