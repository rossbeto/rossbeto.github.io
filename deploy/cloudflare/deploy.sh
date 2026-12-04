#!/usr/bin/env bash
# Cloudflare Workers static assets (an assets-only Worker; decision D-29). See deploy/cloudflare/README.md.
#
#   deploy/cloudflare/deploy.sh doctor [--online]     what a real deploy still needs
#   deploy/cloudflare/deploy.sh local [site_dir]      wrangler dev on 127.0.0.1:$CF_LOCAL_PORT (no account)
#   deploy/cloudflare/deploy.sh preview [site_dir]    a new version with its own URL; live site unchanged
#   deploy/cloudflare/deploy.sh production [site_dir] the live Worker (main only)
set -euo pipefail
HOST=cloudflare
# shellcheck source=deploy/lib.sh
. "$(dirname "${BASH_SOURCE[0]}")/../lib.sh"
LOGIN_HINT="npx --prefix deploy/cloudflare wrangler login (or CLOUDFLARE_API_TOKEN in deploy/cloudflare/.env)"

load_config "$HOST"
check_choice CF_PREVIEW_MODE alias version
HERE="$DEPLOY_ROOT/$HOST"
CONFIG="$HERE/wrangler.jsonc"
cmd=${1:-}
site=${2:-$REPO_ROOT/site}
export WRANGLER_SEND_METRICS=false

stage() {
  local dir
  dir=$(reset_stage "$HOST")
  stage_site "$site" "$dir"
  cp -- "$HERE/_headers" "$dir/_headers"
}

prod_url() {
  if [[ -n ${CF_SUBDOMAIN:-} ]]; then printf 'https://%s.%s.workers.dev' "$CF_WORKER_NAME" "$CF_SUBDOMAIN"; fi
}

case $cmd in
doctor)
  echo "cloudflare: readiness for a real deploy"
  doctor_common wrangler "$site"
  config_name=$(sed -nE 's/^[[:space:]]*"name":[[:space:]]*"([^"]+)".*/\1/p' "$CONFIG" | head -1)
  if [[ -n ${CF_WORKER_NAME:-} && $CF_WORKER_NAME == "$config_name" ]]; then doctor_ok "Worker name '$CF_WORKER_NAME'"; else
    doctor_fail "CF_WORKER_NAME ('${CF_WORKER_NAME:-}') differs from wrangler.jsonc ('$config_name')" "make them equal"
  fi
  doctor_value CF_SUBDOMAIN "set it in deploy/cloudflare/settings.env (dashboard: Workers & Pages -> your subdomain)"
  doctor_value CLOUDFLARE_ACCOUNT_ID "cp deploy/cloudflare/.env.example deploy/cloudflare/.env, then fill it in"
  doctor_auth CLOUDFLARE_API_TOKEN \
    "${XDG_CONFIG_HOME:-$HOME/.config}/.wrangler/config/default.toml" "$HOME/.wrangler/config/default.toml"
  if [[ ${2:-} == --online && $DOCTOR_FAILS == 0 ]]; then "$(cli "$HOST" wrangler)" whoami; fi
  [[ -n $(prod_url) ]] && doctor_info "production URL: $(prod_url)"
  doctor_end
  ;;
local)
  stage
  log "serving .deploy/cloudflare at http://127.0.0.1:$CF_LOCAL_PORT (Ctrl-C stops it); check it with:"
  log "  make deploy-smoke URL=http://127.0.0.1:$CF_LOCAL_PORT"
  serve "$(cli "$HOST" wrangler)" dev --config "$CONFIG" --name "$CF_WORKER_NAME" \
    --ip 127.0.0.1 --port "$CF_LOCAL_PORT"
  ;;
preview | production)
  guard_production "$cmd"
  require CF_WORKER_NAME CLOUDFLARE_ACCOUNT_ID
  if in_ci; then require CLOUDFLARE_API_TOKEN; fi
  branch=$(deploy_branch)
  message="$(deploy_sha) from $branch"
  stage
  out=$(mktemp)
  trap 'rm -f "$out"' EXIT
  wrangler=$(cli "$HOST" wrangler)
  if [[ $cmd == production ]]; then
    run_cli "$out" "$wrangler" deploy --config "$CONFIG" --name "$CF_WORKER_NAME" --message "$message"
    url=$(prod_url)
    [[ -n $url ]] || url=$(last_https_url "$out" 'workers\.dev')
  else
    args=(versions upload --config "$CONFIG" --name "$CF_WORKER_NAME" --message "$message")
    alias=""
    if [[ $CF_PREVIEW_MODE == alias ]]; then
      alias=$(slug "$branch")
      args+=(--preview-alias "$alias")
    fi
    run_cli "$out" "$wrangler" "${args[@]}"
    url=$(last_https_url "$out" 'workers\.dev')
    if [[ -z $url && -n $alias && -n ${CF_SUBDOMAIN:-} ]]; then
      url="https://$alias-$CF_WORKER_NAME.$CF_SUBDOMAIN.workers.dev"
    fi
  fi
  publish_url "$cmd" "$url"
  ;;
*)
  sed -n '2,7p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//' >&2
  exit 2
  ;;
esac
