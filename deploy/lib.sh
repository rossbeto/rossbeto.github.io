# shellcheck shell=bash
# Shared helpers for deploy/<host>/deploy.sh (Phase 008, decisions D-32 to D-37). Sourced, never run.
#
# Every host script has the same four subcommands, all built on these helpers:
#   doctor      what a real deploy still needs (no account needed to run it)
#   local       serve the staged site with the host's emulator on 127.0.0.1 (no account)
#   preview     a real upload to a temporary URL (needs an account)
#   production  a real upload to the live URL: main only, clean and pushed (needs an account)
#
# Environment knobs (all optional):
#   DRY_RUN=1            print the CLI command (tokens as ***) instead of running it
#   DEPLOY_BRANCH        the branch being deployed (CI passes the workflow's `branch` input)
#   DEPLOY_SHA           its commit (CI passes the build job's commit)
#   DEPLOY_STAGE_ROOT    where staged copies go (default: <repo>/.deploy)
#   DEPLOY_NO_DOTENV=1   ignore deploy/<host>/.env (tests)

DEPLOY_ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
REPO_ROOT=$(cd "$DEPLOY_ROOT/.." && pwd)
DEPLOY_STAGE_ROOT=${DEPLOY_STAGE_ROOT:-$REPO_ROOT/.deploy}

log() { printf '%s\n' "$*" >&2; }
die() { log "error: $1"; exit "${2:-1}"; }

# ---------------------------------------------------------------- configuration (D-37)

# load_config_dir <dir>: read <dir>/.env (personal, gitignored), then <dir>/settings.env (committed).
# A variable that is already set wins, so the order is: environment (CI) > .env > settings.env.
# Lines are parsed, never `source`d: `X=$(cmd)` is the literal string "$(cmd)", nothing runs.
load_config_dir() {
  local dir=$1 file line key val
  local files=("$dir/settings.env")
  if [[ -z ${DEPLOY_NO_DOTENV:-} ]]; then files=("$dir/.env" "${files[@]}"); fi
  for file in "${files[@]}"; do
    [[ -f $file ]] || continue
    while IFS= read -r line || [[ -n $line ]]; do
      line=${line%$'\r'}
      [[ $line =~ ^[[:space:]]*(#|$) ]] && continue
      line=$(sed -E 's/[[:space:]]+#.*$//; s/[[:space:]]+$//' <<<"$line")
      [[ $line =~ ^[A-Z][A-Z0-9_]*= ]] || die "$file: not a KEY=value line: ${line%%=*}=…" 2
      key=${line%%=*}
      val=${line#*=}
      if [[ $val =~ ^\"(.*)\"$ || $val =~ ^\'(.*)\'$ ]]; then val=${BASH_REMATCH[1]}; fi
      if [[ -z ${!key+set} ]]; then export "$key=$val"; fi
    done <"$file"
  done
}

load_config() { load_config_dir "$DEPLOY_ROOT/$1"; }

# require VAR...: stop with the names of every missing (or empty) variable.
require() {
  local missing=() v
  for v in "$@"; do [[ -n ${!v:-} ]] || missing+=("$v"); done
  ((${#missing[@]} == 0)) || die "missing: ${missing[*]} (fill in deploy/$HOST/.env, or the GitHub environment '$HOST'; see deploy/$HOST/README.md)" 2
}

# check_choice VAR allowed...: a switch in settings.env must have one of the allowed values.
check_choice() {
  local var=$1 value=${!1:-} a
  shift
  for a in "$@"; do [[ $value == "$a" ]] && return 0; done
  die "$var='$value' is not valid; allowed: $* (deploy/$HOST/settings.env)" 2
}

in_ci() { [[ -n ${GITHUB_ACTIONS:-} ]]; }

# ---------------------------------------------------------------- git: what is deployed (D-33)

deploy_branch() {
  if [[ -n ${DEPLOY_BRANCH:-} ]]; then printf '%s' "$DEPLOY_BRANCH"; return; fi
  git -C "$REPO_ROOT" rev-parse --abbrev-ref HEAD
}

deploy_sha() {
  if [[ -n ${DEPLOY_SHA:-} ]]; then printf '%s' "${DEPLOY_SHA:0:12}"; return; fi
  git -C "$REPO_ROOT" rev-parse --short=12 HEAD
}

tree_dirty() { [[ -n $(git -C "$REPO_ROOT" status --porcelain) ]]; }

# guard_production <target>: production only from main; on the laptop also a clean tree whose HEAD
# is origin/main, so the live site always matches GitHub. A preview only warns about local changes.
guard_production() {
  local target=$1 branch
  branch=$(deploy_branch)
  if [[ $target != production ]]; then
    if ! in_ci && tree_dirty; then log "warning: uncommitted changes are included in this preview"; fi
    return 0
  fi
  [[ $branch == main ]] || die "production deploys only from main (this is '$branch'); use preview"
  in_ci && return 0
  tree_dirty && die "production needs a clean working tree: commit or stash first"
  git -C "$REPO_ROOT" fetch -q origin main || die "could not fetch origin/main"
  [[ $(git -C "$REPO_ROOT" rev-parse HEAD) == $(git -C "$REPO_ROOT" rev-parse origin/main) ]] ||
    die "HEAD is not origin/main: push (or pull) first, so the live site matches GitHub"
}

# slug <text>: a branch name as a URL label (lowercase a-z0-9 and '-', at most 37 characters).
slug() {
  local s
  s=$(tr '[:upper:]' '[:lower:]' <<<"$1" | sed -E 's/[^a-z0-9]+/-/g; s/^-+//; s/-+$//')
  s=${s:0:37}
  printf '%s' "${s%-}"
}

# ---------------------------------------------------------------- staging (D-32)

# reset_stage <host>: an empty .deploy/<host>/ (site/ itself is never modified).
reset_stage() {
  local dir="$DEPLOY_STAGE_ROOT/$1"
  [[ -n $1 && $dir == "$DEPLOY_STAGE_ROOT/"* ]] || die "bad stage directory: $dir"
  rm -rf -- "$dir"
  mkdir -p -- "$dir"
  printf '%s' "$dir"
}

# check_site <site_dir>: the build is there, CV PDF included (a second guard after PORTFOLIO_PDF).
check_site() {
  local site=$1
  [[ -f $site/index.html ]] || die "$site/index.html is missing: run 'make deploy-build' first"
  [[ -f $site/404.html ]] || die "$site/404.html is missing: run 'make deploy-build' first"
  compgen -G "$site/cv/*.pdf" >/dev/null || die "no CV PDF in $site/cv/: build with PORTFOLIO_PDF=required"
}

# stage_site <site_dir> <dest>: copy the built site into dest.
stage_site() {
  check_site "$1"
  mkdir -p -- "$2"
  cp -R -- "$1"/. "$2"/
}

# ---------------------------------------------------------------- CLIs

# cli <host> <bin>: path of the pinned CLI; installed from the lockfile on first use.
cli() {
  local dir="$DEPLOY_ROOT/$1" bin="$DEPLOY_ROOT/$1/node_modules/.bin/$2"
  if [[ ! -x $bin && -z ${DRY_RUN:-} ]]; then
    log "installing the pinned $2 CLI (npm ci in deploy/$1)..."
    npm ci --prefix "$dir" --no-fund --no-audit >&2 ||
      die "could not install the pinned $2 CLI from your npm registry (npm ci --prefix deploy/$1); see deploy/$1/README.md"
  fi
  printf '%s' "$bin"
}

# mask: the arguments, with any token value replaced by ***.
mask() {
  local arg tok masked=()
  for arg in "$@"; do
    for tok in "${VERCEL_TOKEN:-}" "${NETLIFY_AUTH_TOKEN:-}" "${CLOUDFLARE_API_TOKEN:-}"; do
      [[ -n $tok && $arg == *"$tok"* ]] && arg=${arg//"$tok"/***}
    done
    masked+=("$arg")
  done
  printf '%q ' "${masked[@]}"
}

# run_cli <stdout_file> <cmd...>: run a real CLI call (stdout copied to the file for URL parsing).
# With DRY_RUN=1 it prints the masked command and ends the script successfully instead.
run_cli() {
  local out=$1
  shift
  if [[ -n ${DRY_RUN:-} ]]; then
    printf 'DRY_RUN: %s\n' "$(mask "$@")"
    exit 0
  fi
  "$@" | tee "$out"
}

# serve <cmd...>: start a local emulator in the foreground (DRY_RUN prints it instead).
serve() {
  if [[ -n ${DRY_RUN:-} ]]; then
    printf 'DRY_RUN: %s\n' "$(mask "$@")"
    exit 0
  fi
  exec "$@"
}

# ---------------------------------------------------------------- output

strip_ansi() { sed -E $'s/\x1b\\[[0-9;]*[A-Za-z]//g' "$1"; }

# last_https_url <file> [pattern]: the last https URL in a CLI's output (optionally matching a regex).
last_https_url() {
  strip_ansi "$1" | grep -oE 'https://[A-Za-z0-9._~:/?#@!$&*+,;=%-]+' | grep -E "${2:-.}" | tail -1 || true
}

# url_from_json <file> <key>...: the first non-empty key of the first JSON object in the file.
url_from_json() {
  python3 -I -c '
import json, sys
text = open(sys.argv[1], encoding="utf-8").read()
start = text.find("{")
data = json.loads(text[start:]) if start >= 0 else {}
print(next((str(data[k]) for k in sys.argv[2:] if data.get(k)), ""))
' "$@"
}

# publish_url <target> <url>: show the URL; in GitHub Actions also a step output and a summary line.
publish_url() {
  local target=$1 url=$2
  [[ -n $url ]] || die "the deploy ran, but no URL was found in the CLI's output (see above)"
  printf '%s %s: %s\n' "$HOST" "$target" "$url"
  if [[ -n ${GITHUB_OUTPUT:-} ]]; then printf 'url=%s\n' "$url" >>"$GITHUB_OUTPUT"; fi
  if [[ -n ${GITHUB_STEP_SUMMARY:-} ]]; then
    # shellcheck disable=SC2016 # Markdown backticks, not a command substitution
    printf -- '- **%s %s** from `%s` (%s): %s\n' "$HOST" "$target" "$(deploy_branch)" "$(deploy_sha)" "$url" \
      >>"$GITHUB_STEP_SUMMARY"
  fi
}

# ---------------------------------------------------------------- doctor (§13.2)

DOCTOR_FAILS=0
doctor_ok() { printf '  ✓ %s\n' "$1"; }
doctor_fail() {
  printf '  ✗ %s  -> %s\n' "$1" "$2"
  DOCTOR_FAILS=$((DOCTOR_FAILS + 1))
}
doctor_info() { printf '  - %s\n' "$1"; }

# doctor_common <bin>: the checks every host shares (CLI installed, site built, git state).
doctor_common() {
  local bin="$DEPLOY_ROOT/$HOST/node_modules/.bin/$1" site=${2:-$REPO_ROOT/site}
  if command -v node >/dev/null; then doctor_ok "node $(node --version)"; else
    doctor_fail "node is not installed" "install Node 22 LTS"
  fi
  if [[ -x $bin ]]; then doctor_ok "$1 CLI installed (deploy/$HOST/node_modules)"; else
    doctor_fail "$1 CLI not installed" "npm ci --prefix deploy/$HOST"
  fi
  if (check_site "$site") 2>/dev/null; then doctor_ok "site built, CV PDF present"; else
    doctor_fail "no complete build in ${site#"$REPO_ROOT"/}" "make deploy-build"
  fi
  local branch
  branch=$(deploy_branch 2>/dev/null || echo '?')
  if [[ $branch == main ]] && ! tree_dirty; then
    doctor_info "on main with a clean tree: production is possible once pushed"
  else
    doctor_info "on '$branch'$(tree_dirty && echo ', with local changes'): preview only (production needs a clean, pushed main)"
  fi
}

# doctor_value <VAR> <next step>: a required value is set (never prints it).
doctor_value() {
  if [[ -n ${!1:-} ]]; then doctor_ok "$1 is set"; else doctor_fail "$1 is not set" "$2"; fi
}

# doctor_auth <TOKEN_VAR> <login_file...>: a token in the environment, or a CLI login on this machine.
doctor_auth() {
  local var=$1 f
  shift
  if [[ -n ${!var:-} ]]; then doctor_ok "$var is set"; return; fi
  for f in "$@"; do
    if [[ -s $f ]]; then doctor_ok "logged in with the CLI (${f/#"$HOME"/\~})"; return; fi
  done
  doctor_fail "no $var and no CLI login" "$LOGIN_HINT"
}

doctor_end() {
  if ((DOCTOR_FAILS == 0)); then
    printf '%s: ready for a real deploy (make deploy-%s)\n' "$HOST" "$HOST"
    exit 0
  fi
  printf '%s: %d item(s) to do before a real deploy (deploy/%s/README.md, "Going live")\n' \
    "$HOST" "$DOCTOR_FAILS" "$HOST"
  exit 1
}
