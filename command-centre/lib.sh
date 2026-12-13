# Shared by deploy.sh and team.sh. Not run on its own.

# put_value NAME TYPE [--overwrite]   (the value comes on standard input)
#
# Saves a setting in SSM Parameter Store and prints its new version number. The value is handed
# to the AWS CLI in a private temporary file, never on the command line, because command lines
# can be read by other programs on this computer.
put_value() {
  local name="$1" type="$2"; shift 2
  local tmp rc=0
  tmp="$(mktemp)"
  chmod 600 "$tmp"
  cat > "$tmp"
  aws ssm put-parameter --name "$name" --type "$type" "$@" --value "file://$tmp" --query Version --output text || rc=$?
  rm -f "$tmp"
  return "$rc"
}
