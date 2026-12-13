#!/usr/bin/env bash
# Manage who can sign in, and the Google sign-in keys. Changes take effect within one minute.
#
#   command-centre/team.sh list
#   command-centre/team.sh add someone@gmail.com
#   command-centre/team.sh remove someone@gmail.com
#   command-centre/team.sh google            # asks for the Google client ID and secret
#   command-centre/team.sh sign-everyone-out # replaces the session key
#
# Only Gmail addresses and Google Workspace accounts can sign in, whatever is on the list.
# Change the list from one place at a time: two people editing it in the same few seconds can
# overwrite each other. The script notices when that happened and tells you to check.
set -euo pipefail
set +x  # never echo commands here: some of them handle secrets

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck disable=SC1091
source "$here/deploy.conf"
# shellcheck disable=SC1091
source "$here/lib.sh"
SETTINGS_PREFIX="${SETTINGS_PREFIX:-/pm-command-centre}"
export AWS_PROFILE AWS_REGION AWS_DEFAULT_REGION="$AWS_REGION" AWS_PAGER=""
param="$SETTINGS_PREFIX/allowed_emails"

clean() { printf '%s' "$1" | tr '[:upper:]' '[:lower:]' | tr -d '[:space:]'; }
tidy() { tr ',' '\n' | tr '[:upper:]' '[:lower:]' | tr -d ' \t\r' | sed '/^$/d' | sort -u; }

# Read the list and its version number. Stops the script if AWS cannot be read.
# A list that does not exist yet counts as empty, version 0.
load() {
  local state err
  err="$(mktemp)"
  if ! state="$(aws ssm get-parameter --name "$param" --query '[Parameter.Version,Parameter.Value]' --output text 2>"$err")"; then
    if grep -q ParameterNotFound "$err"; then rm -f "$err"; version=0; list=""; return 0; fi
    cat "$err" >&2; rm -f "$err"; exit 1
  fi
  rm -f "$err"
  version="${state%%$'\t'*}"
  list="$(printf '%s' "${state#*$'\t'}" | tidy)"
}

# Write $1 (one address per line) and check nobody else changed the list meanwhile.
store() {
  local wanted="$1" new
  new="$(printf '%s' "$wanted" | paste -sd, - | put_value "$param" String --overwrite)"
  load
  if [ "$new" != "$((before + 1))" ] || [ "$list" != "$wanted" ]; then
    echo "The list was changed by someone else at the same time. It now reads:" >&2
    printf '%s\n' "$list" >&2
    echo "Check it and run the command again if your change is missing." >&2
    exit 1
  fi
}

change() {  # one local change at a time
  if ! mkdir "$here/.team.lock" 2>/dev/null; then
    echo "another team.sh is running here (or crashed: remove $here/.team.lock)" >&2; exit 1
  fi
  trap 'rmdir "$here/.team.lock" 2>/dev/null || true' EXIT
  load; before="$version"
}

case "${1:-list}" in
  list)
    load; printf '%s\n' "$list" ;;
  add)
    email="$(clean "${2:?give an email address}")"
    [[ "$email" =~ ^[^@,]+@[^@,]+\.[^@,]+$ ]] || { echo "that does not look like an email address" >&2; exit 1; }
    change
    if printf '%s\n' "$list" | grep -qxF "$email"; then echo "$email is already on the list"; exit 0; fi
    store "$(printf '%s\n%s\n' "$list" "$email" | sed '/^$/d' | sort -u)"
    echo "added $email. The list is now:"; printf '%s\n' "$list" ;;
  remove)
    email="$(clean "${2:?give an email address}")"
    change
    printf '%s\n' "$list" | grep -qxF "$email" || { echo "$email is not on the list; nothing changed" >&2; exit 1; }
    left="$(printf '%s\n' "$list" | grep -vxF "$email" || true)"
    [ -n "$left" ] || { echo "refusing to empty the list; add someone else first" >&2; exit 1; }
    store "$left"
    echo "removed $email. New pages and downloads stop within one minute; a download already running finishes."
    echo "The list is now:"; printf '%s\n' "$list" ;;
  google)
    read -r -p "Google client ID: " id
    read -r -s -p "Google client secret: " secret; echo
    [ -n "$id" ] && [ -n "$secret" ] || { echo "both values are needed" >&2; exit 1; }
    printf '%s' "$id" | put_value "$SETTINGS_PREFIX/google_client_id" SecureString --overwrite >/dev/null
    printf '%s' "$secret" | put_value "$SETTINGS_PREFIX/google_client_secret" SecureString --overwrite >/dev/null
    unset secret
    echo "saved; sign-in works within one minute" ;;
  sign-everyone-out)
    openssl rand -hex 32 | tr -d '\n' | put_value "$SETTINGS_PREFIX/session_key" SecureString --overwrite >/dev/null
    echo "everyone must sign in again within one minute" ;;
  *)
    sed -n '2,8p' "$0"; exit 1 ;;
esac
