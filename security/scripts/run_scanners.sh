#!/usr/bin/env bash
# run_scanners.sh — optional Angular/npm scanners, redacted into security-reports/raw/
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT" || exit 1
OUT="security-reports/raw"
mkdir -p "$OUT"
REDACT="python3 security/scripts/redact.py"
have() { command -v "$1" >/dev/null 2>&1; }
SUMMARY="$OUT/summary.md"
{ echo "# Scanner summary"; echo "_Generated: $(date -u +%Y-%m-%dT%H:%M:%SZ) — all output redacted_"; echo; } > "$SUMMARY"
note() { echo "- $*" >> "$SUMMARY"; }

if have gitleaks; then
  tmp="$(mktemp)"
  # gitleaks 8.19+ scans repositories with "gitleaks git"; older releases only have "detect".
  if gitleaks git --help >/dev/null 2>&1; then
    gitleaks git . --redact --no-banner --report-format json --report-path "$tmp" >/dev/null 2>&1
  else
    gitleaks detect --source . --redact --no-banner --report-format json --report-path "$tmp" >/dev/null 2>&1
  fi
  $REDACT < "$tmp" > "$OUT/gitleaks.json"; rm -f "$tmp"
  note "gitleaks: done (history included)"
else note "gitleaks: NOT INSTALLED"; fi

if have trufflehog; then
  trufflehog git "file://$ROOT" --json --no-verification --no-update 2>/dev/null | $REDACT > "$OUT/trufflehog.jsonl"
  note "trufflehog: done (unverified mode)"
else note "trufflehog: NOT INSTALLED"; fi

if have semgrep; then
  semgrep scan --metrics=off --quiet --json \
    --config p/typescript --config p/javascript --config p/secrets --config p/owasp-top-ten \
    --exclude node_modules --exclude dist --exclude .angular --exclude coverage --exclude security-reports \
    2>/dev/null | $REDACT > "$OUT/semgrep.json"
  note "semgrep: done (p/typescript p/javascript p/secrets p/owasp-top-ten)"
else note "semgrep: NOT INSTALLED"; fi

if [ -f pnpm-lock.yaml ] && have pnpm; then
  pnpm audit --json 2>/dev/null | $REDACT > "$OUT/pnpm-audit.json"; note "pnpm audit: done"
elif [ -f package-lock.json ] && have npm; then
  npm audit --json --package-lock-only --ignore-scripts 2>/dev/null | $REDACT > "$OUT/npm-audit.json"; note "npm audit: done"
elif [ -f yarn.lock ] && have yarn; then
  yarn npm audit --json 2>/dev/null | $REDACT > "$OUT/yarn-audit.json" || yarn audit --json 2>/dev/null | $REDACT > "$OUT/yarn-audit.json"
  note "yarn audit: done"
elif [ -f package.json ]; then
  note "package audit: no lockfile - missing lockfile is a SEC-SUPPLY finding"
else note "package audit: no package.json"; fi

if [ -x node_modules/.bin/eslint ]; then
  node_modules/.bin/eslint . --ext .ts,.html -f json --no-error-on-unmatched-pattern 2>/dev/null | $REDACT > "$OUT/eslint.json"
  note "eslint: done (project config)"
else note "eslint: not installed locally; skipped"; fi

SRC_INC=(--include='*.ts' --include='*.js' --include='*.html' --include='*.json')
SRC_EXC=(--exclude-dir=node_modules --exclude-dir=dist --exclude-dir=.angular --exclude-dir=coverage --exclude-dir=security-reports --exclude-dir=.claude --exclude-dir=.git)
{
  echo "# environment*.ts keys (public after fileReplacements)"
  grep -rhoE "${SRC_INC[@]}" "${SRC_EXC[@]}" "environment\.[A-Za-z0-9_]+" . 2>/dev/null | sort | uniq -c | sort -rn
  echo
  echo "# Server-side process.env names in server.ts / SSR"
  grep -rhoE --include='*.ts' --include='*.js' "process\.env(\.[A-Z0-9_]+|\[['\"][A-Z0-9_]+['\"]\])" . 2>/dev/null | grep -oE "[A-Z0-9_]+" | sort | uniq -c | sort -rn
} > "$OUT/credential-inventory.txt"
note "credential inventory (names only): written"

{
  echo "# Secret-like files present (paths only)"
  find . \( -path ./.git -o -path ./node_modules -o -path ./dist -o -path ./security -o -path ./security-reports -o -path ./.claude \) -prune -o -type f \( \
      -name '.env' -o -name '.env.*' -o -name '*.pem' -o -name '*.key' -o -name '*.p12' -o -name '*.pfx' \
      -o -name 'credentials*.json' -o -name '*.tfvars' -o -name 'terraform.tfstate*' -o -name '.npmrc' \
    \) -print 2>/dev/null | grep -vE '\.(example|sample|template|dist|tmpl)$'
} > "$OUT/secret-files.txt"
note "secret-file presence: written"

{
  echo "# Claude Code / editor config in this repo (session preflight)"
  git ls-files 2>/dev/null | grep -E '(^|/)(CLAUDE\.md|AGENTS\.md|\.mcp\.json|\.claude/|\.cursor/)' || true
  echo
  echo "# Angular surface (file:line only)"
  ls angular.json project.json nx.json server.ts src/server.ts src/main.ts src/main.server.ts ngsw-config.json 2>/dev/null
  for pat in "bypassSecurityTrust(Html|Style|Script|Url|ResourceUrl)" "nativeElement\.(innerHTML|outerHTML)|insertAdjacentHTML|document\.write" \
             "setProperty\([^)]*innerHTML" "\[innerHTML\]|\[outerHTML\]" "Compiler|JitCompilerFactory|createComponent\(|@angular/compiler['\"]" \
             "withNoXsrfProtection|withXsrfConfiguration|withCredentials" "HttpInterceptorFn|HTTP_INTERCEPTORS|withInterceptors" \
             "allowedHosts|trustProxyHeaders|AngularNodeAppEngine|CommonEngine|REQUEST\b|REQUEST_CONTEXT|TransferState|withHttpTransferCacheOptions" \
             "localStorage|sessionStorage" "canActivate|canMatch|CanActivateFn|CanMatchFn" "returnUrl|window\.location(\.href)?\s*=" \
             "postMessage|addEventListener\(['\"]message" "formatDate\(|digitsInfo|DecimalPipe" "autoCsp|ngCspNonce|CSP_NONCE|trusted-types" \
             "import\.meta\.env\.[A-Z0-9_]+|NG_APP_[A-Z0-9_]+"; do
    echo "## $pat"
    grep -rnE "${SRC_INC[@]}" "${SRC_EXC[@]}" "$pat" . 2>/dev/null | cut -d: -f1,2 | head -100
  done
  echo
  echo "# Legacy AngularJS 1.x (EOL 2021-12-31) - any hit is a finding"
  grep -nE '"(angular|angular-sanitize|angular-route|@angular/upgrade)"\s*:' package.json 2>/dev/null
  grep -rlE "${SRC_INC[@]}" "${SRC_EXC[@]}" "angular\.module\(|ng-app=|ng-bind-html|\\\$sce|\\\$compile|angular(\.min)?\.js([^o]|$)" . 2>/dev/null | head -50
  echo
  echo "# Lockfile versions hit by the 2025 npm worms (check vendor lists for the full set)"
  grep -nE 'ngx-bootstrap.{0,40}(18\.1\.4|19\.0\.[34]|20\.0\.[3-6])|ngx-toastr.{0,40}19\.0\.[12]|@ctrl/tinycolor.{0,40}4\.1\.[12]' \
    package.json package-lock.json pnpm-lock.yaml yarn.lock 2>/dev/null | cut -c1-200 | head -20
} > "$OUT/angular-surface.txt"
note "Angular surface inventory: written"

python3 security/scripts/scan_unicode.py 2>/dev/null | grep -vE '^(security/|\.claude/)' > "$OUT/hidden-unicode.txt" || true
note "hidden-unicode: done"

if have osv-scanner; then
  osv-scanner scan source -r --format json . 2>/dev/null | $REDACT > "$OUT/osv.json" || true
  note "osv-scanner: done"
else note "osv-scanner: not installed"; fi

if [ -d .github/workflows ] && have zizmor; then
  zizmor --format json .github/workflows 2>/dev/null | $REDACT > "$OUT/zizmor.json"; note "zizmor: done"
fi
if ls Dockerfile* >/dev/null 2>&1 && have hadolint; then
  hadolint -f json Dockerfile* 2>/dev/null | $REDACT > "$OUT/hadolint.json"; note "hadolint: done"
fi

if [ -d dist ]; then
  find dist -type f \( -name '*.js' -o -name '*.map' -o -name '*.html' -o -name '*.json' \) 2>/dev/null \
    | while read -r f; do python3 security/scripts/redact.py --check "$f" 2>/dev/null; done > "$OUT/client-bundle-scan.txt"
  note "client bundle scan (existing dist/): done - never runs ng build"
else note "client bundle scan: no dist/ present (kit never runs ng build)"; fi

if [ -d dist ]; then
  find dist -type f -name '*.map' 2>/dev/null > "$OUT/source-maps.txt"
  note "source maps in dist/: $(wc -l < "$OUT/source-maps.txt") (production source maps are a SEC-CLIENT finding unless access-controlled)"
  if have retire; then
    retire --path dist --outputformat json 2>/dev/null | $REDACT > "$OUT/retire.json"; note "retire.js: done (dist/)"
  else note "retire.js: not installed (npm i -g retire) - detects AngularJS/jQuery in bundles"; fi
fi

if have cyclonedx-npm && [ -f package-lock.json ]; then
  cyclonedx-npm --package-lock-only --output-format JSON --output-file "$OUT/sbom.cdx.json" >/dev/null 2>&1 \
    && note "SBOM (CycloneDX npm): done" || note "SBOM: cyclonedx-npm failed"
else note "SBOM: cyclonedx-npm not installed or no package-lock.json (install @cyclonedx/cyclonedx-npm)"; fi

ngver="$(grep -hoE '"@angular/core"\s*:\s*"[^"]+"' package.json 2>/dev/null | head -1)"
note "angular declared: ${ngver:-none found}"
ngmajor="$(printf '%s' "$ngver" | grep -oE '[0-9]+' | head -1)"
if [ -n "$ngmajor" ]; then
  if [ "$ngmajor" -le 20 ]; then note "EOL HINT: Angular $ngmajor is unsupported (v20 and older; checked 2026-12-22) - SEC-SUPPLY finding"
  else note "support hint: Angular 22 Active, 21 LTS (to 2027-06); require the latest 22.3.x / 21.2.x patch"; fi
fi
grep -qE '"@nguniversal/' package.json 2>/dev/null && note "EOL HINT: @nguniversal/* is unmaintained and unpatched for SSR SSRF advisories"
nodereq="$(grep -hoE '"node"\s*:\s*"[^"]+"' package.json 2>/dev/null | head -1)"
[ -f .nvmrc ] && nodereq="$nodereq .nvmrc=$(head -c 20 .nvmrc)"
note "node engine: ${nodereq:-not declared} (Node 20 reached EOL April 2026; Angular 22 needs Node 22/24/26)"

echo >> "$SUMMARY"
echo "Raw results: \`$OUT/\`" >> "$SUMMARY"
cat "$SUMMARY"
