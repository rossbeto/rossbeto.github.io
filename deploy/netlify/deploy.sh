#!/usr/bin/env bash
# Netlify, uploading the finished site (no Netlify build; decision D-30). See deploy/netlify/README.md.
#
#   deploy/netlify/deploy.sh doctor [--online]     what a real deploy still needs
#   deploy/netlify/deploy.sh local [site_dir]      netlify dev --offline on 127.0.0.1:$NETLIFY_LOCAL_PORT
#   deploy/netlify/deploy.sh preview [site_dir]    a draft deploy (free); the live site is unchanged
#   deploy/netlify/deploy.sh production [site_dir] the live site (main only; 15 credits per deploy)
set -euo pipefail
HOST=netlify
# shellcheck source=deploy/lib.sh
. "$(dirname "${BASH_SOURCE[0]}")/../lib.sh"
LOGIN_HINT="npx --prefix deploy/netlify netlify login (or NETLIFY_AUTH_TOKEN in deploy/netlify/.env)"

load_config "$HOST"
check_choice NETLIFY_PREVIEW_ALIAS on off
HERE="$DEPLOY_ROOT/$HOST"
cmd=${1:-}
site=${2:-$REPO_ROOT/site}
export NETLIFY_TELEMETRY_DISABLED=1

stage() {
  STAGE=$(reset_stage "$HOST")
  stage_site "$site" "$STAGE"
  cp -- "$HERE/_headers" "$STAGE/_headers"
}

case $cmd in
doctor)
  echo "netlify: readiness for a real deploy"
  doctor_common netlify "$site"
  doctor_value NETLIFY_SITE_ID "cp deploy/netlify/.env.example deploy/netlify/.env, then fill it in"
  doctor_auth NETLIFY_AUTH_TOKEN "${XDG_CONFIG_HOME:-$HOME/.config}/netlify/config.json"
  if [[ ${2:-} == --online && $DOCTOR_FAILS == 0 ]]; then "$(cli "$HOST" netlify)" status; fi
  doctor_info "production URL (once the site exists): $NETLIFY_PROD_URL"
  doctor_info "each production deploy costs 15 of the 300 monthly credits; previews are free"
  doctor_end
  ;;
local)
  stage
  log "serving .deploy/netlify at http://127.0.0.1:$NETLIFY_LOCAL_PORT (Ctrl-C stops it); check it with:"
  log "  make deploy-smoke URL=http://127.0.0.1:$NETLIFY_LOCAL_PORT"
  netlify=$(cli "$HOST" netlify)
  cd "$STAGE" # no repo files around: nothing for netlify dev to detect or build
  serve "$netlify" dev --offline --dir . --port "$NETLIFY_LOCAL_PORT" --no-open
  ;;
preview | production)
  guard_production "$cmd"
  require NETLIFY_SITE_ID
  if in_ci; then require NETLIFY_AUTH_TOKEN; fi
  branch=$(deploy_branch)
  stage
  out=$(mktemp)
  trap 'rm -f "$out"' EXIT
  args=(deploy --no-build --dir "$STAGE" --site "$NETLIFY_SITE_ID" --message "$(deploy_sha) from $branch" --json)
  if [[ $cmd == production ]]; then
    args+=(--prod)
  elif [[ $NETLIFY_PREVIEW_ALIAS == on ]]; then
    args+=(--alias "$(slug "$branch")")
  fi
  run_cli "$out" "$(cli "$HOST" netlify)" "${args[@]}"
  if [[ $cmd == production ]]; then url=$(url_from_json "$out" url deploy_url); else
    url=$(url_from_json "$out" deploy_url url)
  fi
  publish_url "$cmd" "$url"
  ;;
*)
  sed -n '2,7p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//' >&2
  exit 2
  ;;
esac
