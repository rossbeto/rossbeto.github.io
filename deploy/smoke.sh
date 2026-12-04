#!/usr/bin/env bash
# Smoke-check a deployed copy of the site (Phase 008). Host-neutral, curl only: the same checks run
# against a local emulator (http://127.0.0.1:8787) and a real host (https://…).
#
#   deploy/smoke.sh <base_url>        exit 0 when every check passes
set -uo pipefail

base=${1:?usage: deploy/smoke.sh <base_url>}
base=${base%/}
fails=0
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
CURL=(curl -sS --max-time 20 --retry 2 --retry-connrefused)

ok() { printf '  ✓ %s\n' "$1"; }
bad() {
  printf '  ✗ %s\n' "$1"
  fails=$((fails + 1))
}
# fetch <path> <name>: GET; body in $tmp/<name>.body, headers in $tmp/<name>.head; prints the status.
fetch() {
  "${CURL[@]}" -o "$tmp/$2.body" -D "$tmp/$2.head" -w '%{http_code}' "$base$1" 2>/dev/null || echo 000
}
header() { grep -i "^$2:" "$tmp/$1.head" | tail -1 | cut -d: -f2- | tr -d '\r' | sed 's/^ *//'; }

echo "smoke: $base"

# 1. home page
code=$(fetch / home)
if [[ $code == 200 ]] && grep -q "A Coder's CV" "$tmp/home.body"; then ok "/ returns 200 with the site title"; else
  bad "/ returned $code, or the title 'A Coder's CV' is missing"
fi

# 2. CV page and its PDF
code=$(fetch /cv/ cv)
pdf=$(grep -oE 'href="[^"]+\.pdf"' "$tmp/cv.body" 2>/dev/null | head -1 | sed -E 's/^href="(.*)"$/\1/')
if [[ $code == 200 && -n $pdf ]]; then
  case $pdf in
  http*) pdf_url=$pdf ;;
  /*) pdf_url=$base$pdf ;;
  *) pdf_url=$base/cv/$pdf ;;
  esac
  result=$("${CURL[@]}" -o /dev/null -w '%{http_code} %{content_type}' "$pdf_url" 2>/dev/null || echo 000)
  if [[ $result == "200 application/pdf"* ]]; then ok "/cv/ links the CV PDF, served as application/pdf"; else
    bad "the CV PDF ($pdf_url) returned '$result'"
  fi
else
  bad "/cv/ returned $code, or has no PDF link"
fi

# 3. /cv without the slash: served, or redirected to /cv/
result=$("${CURL[@]}" -o /dev/null -w '%{http_code} %{redirect_url}' "$base/cv" 2>/dev/null || echo 000)
case $result in
"200 "*) ok "/cv is served directly" ;;
30[1278]" "*/cv/) ok "/cv redirects to /cv/" ;;
*) bad "/cv returned '$result' (expected 200, or a redirect to /cv/)" ;;
esac

# 4. unknown path: our 404 page, with status 404
code=$(fetch /no-such-page-smoke/ missing)
if [[ $code == 404 ]] && grep -q "home page" "$tmp/missing.body"; then ok "unknown paths get the site's 404 page, status 404"; else
  bad "an unknown path returned $code, or not the site's 404 page"
fi

# 5. sitemap
code=$(fetch /sitemap.xml sitemap)
if [[ $code == 200 ]]; then ok "/sitemap.xml returns 200"; else bad "/sitemap.xml returned $code"; fi

# 6. security headers (the same set on every host; decision D-36)
expect=(
  "X-Content-Type-Options|nosniff"
  "Referrer-Policy|strict-origin-when-cross-origin"
  "X-Frame-Options|DENY"
  "Content-Security-Policy|frame-ancestors 'none'"
  "Permissions-Policy|camera=(), microphone=(), geolocation=()"
)
for pair in "${expect[@]}"; do
  name=${pair%%|*}
  want=${pair#*|}
  got=$(header home "$name")
  if [[ $got == "$want" ]]; then ok "header $name"; else bad "header $name is '${got:-missing}', expected '$want'"; fi
done

# 7. the host's headers file itself is not served
code=$(fetch /_headers headersfile)
if [[ $code != 200 ]] || ! grep -q "X-Content-Type-Options" "$tmp/headersfile.body"; then
  ok "/_headers is not served"
else
  bad "/_headers is served as a file"
fi

if ((fails == 0)); then
  echo "smoke: all checks passed"
  exit 0
fi
echo "smoke: $fails check(s) failed"
exit 1
