#!/usr/bin/env bash
# Run from a permanent checkout. Use --files-only for a staged or offline install.
set -eu
DRY=0
HOST=codex
FILES=0
DEPS=0
STUDIO="$HOME/Documents/my-studio"
while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) DRY=1 ;;
    --dependencies) DEPS=1 ;;
    --files-only) FILES=1 ;;
    --studio) shift; STUDIO="${1:?missing studio directory}" ;;
    --host) shift; HOST="${1:?missing host}" ;;
    *) echo "Unknown option: $1" >&2; exit 2 ;;
  esac
  shift
done
case "$HOST" in codex|claude) ;; *) echo "Choose codex or claude" >&2; exit 2 ;; esac
HERE="$(cd "$(dirname "$0")/.." && pwd)"
[ "$STUDIO" != / ] && [ "$STUDIO" != "$HOME" ] || exit 2
if [ "$DRY" = 1 ]; then
  echo "Would set up $HOST in $STUDIO using $HERE (files-only=$FILES). Existing files preserved."
  exit 0
fi
if [ "$DEPS" = 1 ] && [ "$FILES" = 0 ]; then
FAILED=0
NODE_SHADOW=0

ok()   { printf '  \033[32m✓\033[0m %s\n' "$1"; }
todo() { printf '  \033[33m→\033[0m %s\n' "$1"; }
bad()  { printf '  \033[31m✗\033[0m %s\n' "$1"; FAILED=1; }
run()  { if [ $DRY = 1 ]; then echo "    [dry-run] $*"; else "$@"; fi; }

case "$(uname -s)" in
  Darwin) OS=mac ;;
  MINGW*|MSYS*|CYGWIN*) OS=win ;;
  *) echo "This installer supports macOS and Windows (Git Bash). Follow SETUP.md by hand on Linux."; exit 1 ;;
esac
echo "AI video studio setup, $([ $OS = mac ] && echo macOS || echo Windows)$([ $DRY = 1 ] && echo ' (dry run)')"

# Windows: winget puts new tools where this shell can't see them until a new session; look there too.
if [ $OS = win ]; then
  LAD="$(cygpath -u "${LOCALAPPDATA:-$HOME/AppData/Local}")"
  export PATH="$LAD/Microsoft/WinGet/Links:/c/Program Files/nodejs:$LAD/Programs/Python/Python312:$LAD/Programs/Python/Python312/Scripts:$PATH"
  WINGET="winget.exe"
  wg() { run "$WINGET" install -e --id "$1" --silent --accept-source-agreements --accept-package-agreements; }
  command -v "$WINGET" >/dev/null 2>&1 || { bad "winget is missing: install 'App Installer' from the Microsoft Store, then run the setup again."; exit 1; }
  ok "winget"
fi

# 1. Homebrew (Mac only; needs the student's password once, so your agent can't do it for them)
if [ $OS = mac ]; then
  if command -v brew >/dev/null 2>&1; then
    ok "Homebrew"
  else
    bad "Homebrew is missing. Open the Terminal app, paste this, press Return and type your Mac password when asked:"
    echo '      /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"'
    echo "    Then ask your agent to run the setup again."
    exit 1
  fi
  BREW_BIN="$(brew --prefix)/bin"
fi

# 2. ffmpeg with libass (captions need it; Homebrew's plain ffmpeg lacks it, Gyan's Windows build has it)
if [ $OS = mac ]; then
  if [ -x "$(brew --prefix)/opt/ffmpeg-full/bin/ffmpeg" ]; then ok "ffmpeg-full"
  else todo "installing ffmpeg-full (a few minutes)"; run brew install ffmpeg-full && ok "ffmpeg-full" || bad "ffmpeg-full did not install"; fi
else
  if command -v ffmpeg >/dev/null 2>&1; then ok "ffmpeg"
  else todo "installing ffmpeg (a few minutes)"; wg Gyan.FFmpeg && ok "ffmpeg" || bad "ffmpeg did not install"; fi
fi

# 3. Node 22 or newer (HyperFrames renders graphics with it)
node_major() { "$1" -p 'process.versions.node.split(".")[0]' 2>/dev/null || echo 0; }
NODE_NOW="$(command -v node || true)"
if [ -n "$NODE_NOW" ] && [ "$(node_major "$NODE_NOW")" -ge 22 ]; then
  ok "Node $("$NODE_NOW" --version)"
else
  todo "installing Node (current release; on Windows, click Yes if asked)"
  if [ $OS = mac ]; then run brew install node || bad "Node did not install"
  else wg OpenJS.NodeJS || bad "Node did not install"; fi
  if [ $OS = mac ] && [ $DRY = 0 ] && [ -n "$NODE_NOW" ] && [ "$NODE_NOW" != "$BREW_BIN/node" ]; then
    todo "an older Node ($NODE_NOW) comes first on your PATH; use $BREW_BIN/node"
    NODE_SHADOW=1
  fi
fi

# 4. Python 3.9+ (the film command). On Windows `python3` may be a Store placeholder, so test each name.
find_python() {
  for c in python3 python py; do
    if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' >/dev/null 2>&1; then
      echo "$c"; return
    fi
  done
}
PY="$(find_python)"
if [ -n "$PY" ]; then
  ok "Python $("$PY" -c 'import platform; print(platform.python_version())')"
else
  todo "installing Python"
  if [ $OS = mac ]; then run brew install python; else wg Python.Python.3.12; fi
  PY="$(find_python)"
  if [ -n "$PY" ]; then ok "Python"; elif [ $DRY = 1 ]; then PY=python3; else bad "Python did not install"; fi
fi

[ "$FAILED" = 0 ] || exit 1
fi
if [ "$FILES" = 0 ]; then
  if [ "$HOST" = codex ]; then
    codex plugin marketplace add "$HERE"
    codex plugin add film-studio@saqr-film
  else
    claude plugin marketplace add "$HERE"
    claude plugin install film-studio@saqr-film
  fi
fi
mkdir -p "$STUDIO/productions"
copy_new() {
  if [ ! -e "$2" ] && [ ! -L "$2" ]; then cp -n "$1" "$2"
  elif ! cmp -s "$1" "$2"; then echo "Preserved $2. Review changes against $1 locally."; fi
}
for file in .film-studio .gitignore .env.example README.md AGENTS.md CLAUDE.md; do
  copy_new "$HERE/starter/$file" "$STUDIO/$file"
done
# Protect older productions without changing owner-managed files.
if ! cmp -s "$HERE/starter/.gitignore" "$STUDIO/.gitignore"; then
  copy_new "$HERE/starter/.gitignore" "$STUDIO/productions/.gitignore"
  echo "Review both ignore files before sharing. Keep .env variants and all ledgers private."
fi
find "$STUDIO/productions" -type f \( -name takes.csv -o -name .pending_jobs.json -o -name .uploads.json \) -print0 |
while IFS= read -r -d '' ledger; do
  if [[ "$ledger" != */takes.csv ]] || grep -Eiq 'https?://|data:' "$ledger"; then
    printf 'Private ledger, exclude from sharing and check if already tracked: %q\n' "$ledger" >&2
  fi
done
umask 077
if [ ! -e "$STUDIO/.env" ] && [ ! -L "$STUDIO/.env" ]; then
  cp -n "$HERE/starter/.env.example" "$STUDIO/.env"
fi
if [ ! -e "$STUDIO/film" ] && [ ! -L "$STUDIO/film" ]; then
  printf '#!/usr/bin/env bash\nexec bash %q "$@"\n' "$HERE/film-studio/bin/film" > "$STUDIO/film"
  chmod +x "$STUDIO/film"
else
  echo "Preserved existing launcher. Verify it points to $HERE/film-studio/bin/film."
fi
echo "Studio files ready in $STUDIO. Keep this checkout at $HERE."
if [ "$FILES" = 0 ]; then (cd "$STUDIO" && bash "$HERE/film-studio/bin/film" doctor); fi
