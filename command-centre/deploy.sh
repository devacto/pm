#!/usr/bin/env bash
# Build the site and put it on AWS. Safe to run again; each run replaces the pages and the code.
#
#   cp command-centre/deploy.conf.example command-centre/deploy.conf   # once, then fill it in
#   command-centre/deploy.sh
#
# It creates (or updates) one CloudFormation stack: a private bucket, a Lambda and its URL.
# Secrets live in SSM Parameter Store. This script creates the session key and the first
# team list entry if they are missing; Google's client ID and secret are set with team.sh.
set -euo pipefail
set +x  # never echo commands here: some of them handle secrets

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo="$(dirname "$here")"
# shellcheck disable=SC1091
source "$here/deploy.conf"
# shellcheck disable=SC1091
source "$here/lib.sh"
: "${AWS_PROFILE:?set AWS_PROFILE in deploy.conf}" "${AWS_REGION:?set AWS_REGION}" "${BUCKET_NAME:?set BUCKET_NAME}"
STACK_NAME="${STACK_NAME:-pm-command-centre}"
SETTINGS_PREFIX="${SETTINGS_PREFIX:-/pm-command-centre}"
export AWS_PROFILE AWS_REGION AWS_DEFAULT_REGION="$AWS_REGION" AWS_PAGER=""

echo "== 1/6 Who am I on AWS"
aws sts get-caller-identity --query Arn --output text

echo "== 2/6 Build pages"
(cd "$repo" && uv run command-centre/build.py --release)

echo "== 3/6 Test and bundle the app"
(cd "$here/app" && { [ -d node_modules ] || npm ci --no-audit --no-fund; } && npm test --silent >/dev/null && echo "tests pass")
rm -rf "$here/build/lambda" && mkdir -p "$here/build/lambda"
(cd "$here/app" && npx esbuild src/lambda.mjs --bundle --platform=node --target=node24 --format=esm \
  --outfile="$here/build/lambda/index.mjs" --log-level=warning \
  --banner:js="import{createRequire}from'node:module';const require=createRequire(import.meta.url);")
mkdir -p "$here/build/lambda/site"
cp -R "$here/dist/pages" "$here/dist/static" "$here/dist/templates" "$here/dist/downloads.json" "$here/build/lambda/site/"
# Screenshots for the Tools section. The app serves them only to signed-in people.
if [ -d "$here/dist/shots" ]; then cp -R "$here/dist/shots" "$here/build/lambda/site/"; fi
(cd "$here/build/lambda" && rm -f ../lambda.zip && zip -qr ../lambda.zip .)
echo "bundle: $(du -h "$here/build/lambda.zip" | cut -f1)"

stack() {
  aws cloudformation deploy --stack-name "$STACK_NAME" --template-file "$here/infra/template.yaml" \
    --capabilities CAPABILITY_IAM --no-fail-on-empty-changeset \
    --parameter-overrides \
      "BucketName=$BUCKET_NAME" \
      "SettingsPrefix=$SETTINGS_PREFIX" \
      "PublicBaseUrl=$1" \
      "CustomDomain=${CUSTOM_DOMAIN:-}" \
      "AcmCertificateArn=${ACM_CERTIFICATE_ARN:-}"
}
output() { aws cloudformation describe-stacks --stack-name "$STACK_NAME" --query "Stacks[0].Outputs[?OutputKey=='$1'].OutputValue" --output text; }

echo "== 4/6 Create or update the AWS resources"
if [ -n "${CUSTOM_DOMAIN:-}" ] && [ -z "${PUBLIC_BASE_URL:-}" ]; then
  PUBLIC_BASE_URL="https://$CUSTOM_DOMAIN"
fi
base="${PUBLIC_BASE_URL:-}"
if [ -z "$base" ]; then
  base="$(output SiteUrl 2>/dev/null | sed 's:/*$::' || true)"
fi
stack "${base:-https://placeholder.invalid}"
if [ -z "${PUBLIC_BASE_URL:-}" ]; then
  url="$(output SiteUrl | sed 's:/*$::')"
  if [ "$url" != "$base" ]; then base="$url"; stack "$base"; fi
fi

echo "== 5/6 Settings"
have() { aws ssm get-parameter --name "$SETTINGS_PREFIX/$1" >/dev/null 2>&1; }
# True while a setting still holds the placeholder. The value is compared here and never printed.
unset_yet() { [ "$(aws ssm get-parameter --name "$SETTINGS_PREFIX/$1" --with-decryption --query Parameter.Value --output text)" = "not-set-yet" ]; }
if ! have session_key; then
  openssl rand -hex 32 | tr -d '\n' | put_value "$SETTINGS_PREFIX/session_key" SecureString >/dev/null
  echo "created a new session key"
fi
team_ready=yes
if ! have allowed_emails; then
  if [ -n "${OWNER_EMAIL:-}" ]; then
    printf '%s' "$OWNER_EMAIL" | tr '[:upper:]' '[:lower:]' | tr -d '[:space:]' | put_value "$SETTINGS_PREFIX/allowed_emails" String >/dev/null
    echo "team list started with the owner's address"
  else
    team_ready=no
  fi
fi
google_ready=yes
for name in google_client_id google_client_secret; do
  if ! have "$name"; then
    printf '%s' "not-set-yet" | put_value "$SETTINGS_PREFIX/$name" SecureString >/dev/null
  fi
  if unset_yet "$name"; then google_ready=no; fi
done

echo "== 6/6 Upload the code"
fn="$(output FunctionName)"
aws lambda update-function-code --function-name "$fn" --zip-file "fileb://$here/build/lambda.zip" --query LastModified --output text
aws lambda wait function-updated --function-name "$fn"

echo
echo "Site: $base"
cf_domain="$(output CloudFrontDomain 2>/dev/null || true)"
if [ -n "$cf_domain" ] && [ "$cf_domain" != "None" ]; then
  echo "CloudFront target: $cf_domain"
fi
if [ "$google_ready" = no ]; then
  cat <<EOF
Google sign-in is not set up yet, so the site answers "temporarily unavailable" for now.
In Google Cloud Console create an OAuth client of type
"Web application" with this authorised redirect URI:

    $base/auth/callback

Then run:  command-centre/team.sh google
EOF
fi
if [ "$team_ready" = no ]; then
  echo "Nobody is on the team list yet, so the site stays closed. Run:  command-centre/team.sh add <address>"
fi
echo "Copy the files:  python3 -I command-centre/sync_s3.py --bucket $BUCKET_NAME --profile $AWS_PROFILE"
