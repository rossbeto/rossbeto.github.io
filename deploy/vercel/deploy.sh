#!/usr/bin/env bash
# Vercel (Hobby), uploading the finished site (no Vercel build; decision D-30). See deploy/vercel/README.md.
#
#   deploy/vercel/deploy.sh doctor [--online]     what a real deploy still needs
#   deploy/vercel/deploy.sh local [site_dir]      stage only: Vercel has no emulator without an account
#   deploy/vercel/deploy.sh preview [site_dir]    a preview deployment; the live site is unchanged
#   deploy/vercel/deploy.sh production [site_dir] the live site (main only)
#
# VERCEL_MODE (settings.env): prebuilt = a Build Output API folder + `vercel deploy --prebuilt`;
# static = the plain folder + vercel.json. Both are written and tested; the first real deploy picks.
set -euo pipefail
HOST=vercel
# shellcheck source=deploy/lib.sh
. "$(dirname "${BASH_SOURCE[0]}")/../lib.sh"
LOGIN_HINT="npx --prefix deploy/vercel vercel login (or VERCEL_TOKEN in deploy/vercel/.env)"

load_config "$HOST"
check_choice VERCEL_MODE prebuilt static
HERE="$DEPLOY_ROOT/$HOST"
cmd=${1:-}
site=${2:-$REPO_ROOT/site}
export VERCEL_TELEMETRY_DISABLED=1

# stage: .deploy/vercel/ ready for `vercel deploy` run in it.
#   prebuilt: .vercel/output/config.json + .vercel/output/static/<site>
#   static:   <site> + vercel.json
stage() {
  STAGE=$(reset_stage "$HOST")
  if [[ $VERCEL_MODE == prebuilt ]]; then
    stage_site "$site" "$STAGE/.vercel/output/static"
    cp -- "$HERE/config.json" "$STAGE/.vercel/output/config.json"
  else
    stage_site "$site" "$STAGE"
    cp -- "$HERE/vercel.json" "$STAGE/vercel.json"
  fi
}

case $cmd in
doctor)
  echo "vercel: readiness for a real deploy"
  doctor_common vercel "$site"
  doctor_ok "VERCEL_MODE=$VERCEL_MODE"
  doctor_value VERCEL_ORG_ID "cp deploy/vercel/.env.example deploy/vercel/.env, then fill it in (vercel link)"
  doctor_value VERCEL_PROJECT_ID "cp deploy/vercel/.env.example deploy/vercel/.env, then fill it in (vercel link)"
  data=${XDG_DATA_HOME:-$HOME/.local/share}
  doctor_auth VERCEL_TOKEN "$data/com.vercel.cli/auth.json" "${XDG_CONFIG_HOME:-$HOME/.config}/com.vercel.cli/auth.json"
  if [[ ${2:-} == --online && $DOCTOR_FAILS == 0 ]]; then "$(cli "$HOST" vercel)" whoami; fi
  doctor_info "production URL (once the project exists): $VERCEL_PROD_URL"
  doctor_info "turn Vercel Authentication off for previews, or the smoke test gets 401"
  doctor_end
  ;;
local)
  stage
  log "staged ${STAGE#"$REPO_ROOT"/} ($VERCEL_MODE mode). Vercel has no local emulator without an account"
  log "(vercel dev needs a login and a linked project), so Vercel gets static checks only: make check."
  ;;
preview | production)
  guard_production "$cmd"
  require VERCEL_ORG_ID VERCEL_PROJECT_ID
  if in_ci; then require VERCEL_TOKEN; fi
  stage
  out=$(mktemp)
  trap 'rm -f "$out"' EXIT
  args=(deploy --cwd "$STAGE" --yes)
  if [[ $VERCEL_MODE == prebuilt ]]; then args+=(--prebuilt); fi
  if [[ $cmd == production ]]; then args+=(--prod); fi
  if [[ -n ${VERCEL_TOKEN:-} ]]; then args+=(--token "$VERCEL_TOKEN"); fi
  run_cli "$out" "$(cli "$HOST" vercel)" "${args[@]}"
  publish_url "$cmd" "$(last_https_url "$out" 'vercel\.app')"
  ;;
*)
  sed -n '2,10p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//' >&2
  exit 2
  ;;
esac
