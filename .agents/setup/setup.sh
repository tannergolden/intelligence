#!/bin/sh
# Install the universal rules, the skills, the prompts and the guard for every agent on this machine, and
# keep them at the latest release.
#
# On a Mac, run it once with `sh setup.sh`. It then runs again every day at 9 am, or when the Mac next
# wakes. For a cloud agent, paste this whole file at the end of the setup script of its environment.
# `sh ~/.agents/setup/setup.sh remove` takes everything out again.
#
# It takes full releases by itself, and only when the owner's own key signed the tag, so a stolen GitHub login
# is not enough to reach this machine. That release's own install.py does the installing, so a pasted copy
# of this file stays good until the key changes. It always exits 0, because a setup script that fails can
# stop a cloud session. On a Mac a problem shows a notification. Anywhere else it leaves a notice where the
# rules belong, so the agent says so before it works.
set -eu

# The public half of the key that signs the release tags.
SIGNER='ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIOZxsiq8CKg7wfSIljADrPSNxziBCt/JoyeRFsD09S0W'
SOURCE='https://github.com/tannergolden/intelligence.git'
# One tag to install in place of the latest release, such as a candidate to try: `sh setup.sh v1.1.0-rc.1`.
WANTED="${1:-}"
HERE="$HOME/.agents/setup"
COPY="$HERE/intelligence.git"
NAME='universal-rules'
JOB="$HOME/Library/LaunchAgents/$NAME.plist"
work=''
problem='The setup stopped early'

leave_notice() {
  for file in .claude/CLAUDE.md .codex/AGENTS.md .copilot/copilot-instructions.md .gemini/AGENTS.md; do
    # The rules that are there already are better than a notice, even when they are old.
    if grep -qs -e 'UNIVERSAL RULES: START' -e 'SEC-001' "$HOME/$file"; then continue; fi
    mkdir -p "$(dirname "$HOME/$file")"
    cat - "$HOME/$file" > "$HOME/$file.new" 2> /dev/null << 'NOTICE' || true
<!-- UNIVERSAL RULES: START -->

# The Universal Rules Are Missing

This machine could not install your user's universal rules. Before any work, tell your user so. Then
read the exact text of https://raw.githubusercontent.com/tannergolden/intelligence/Release/.agents/AGENTS.md,
not a summary, and follow it. If you can't open it, stop and ask your user to paste the rules.

<!-- UNIVERSAL RULES: END -->

NOTICE
    mv "$HOME/$file.new" "$HOME/$file"
  done
}

finish() {
  [ -z "$work" ] || rm -rf "$work"
  if [ -n "$problem" ]; then
    echo "universal rules: $problem" >&2
    if command -v osascript > /dev/null; then
      osascript -e "display notification \"$problem\" with title \"Universal rules not updated\"" || true
    else
      leave_notice
    fi
  fi
  exit 0
}
trap finish EXIT

stop() {
  problem="$1"
  exit 1
}

copy() {
  git --git-dir="$COPY" "$@"
}

if [ "$WANTED" = remove ]; then
  python3 -I "$HERE/install.py" remove || stop 'Not everything could be removed'
  if [ -e "$JOB" ]; then
    rm "$JOB"
    # Last, because it ends this script when the daily run is what started it.
    launchctl bootout "gui/$(id -u)/$NAME" || true
  fi
  problem=''
  exit 0
fi

for program in git python3 ssh-keygen; do
  command -v "$program" > /dev/null || stop "$program is missing"
done
mkdir -p "$HERE"
if ! { [ -d "$COPY" ] || git clone --quiet --bare "$SOURCE" "$COPY"; } ||
  ! copy fetch --quiet --prune "$SOURCE" '+refs/tags/*:refs/tags/*'; then
  # A Mac is often offline for a while, so only two weeks of it are worth a notification.
  [ -e "$HERE/checked" ] || stop 'GitHub could not be read'
  [ -z "$(find "$HERE/checked" -mtime +14)" ] || stop 'GitHub could not be read for two weeks'
  echo 'universal rules: GitHub could not be read, the next run tries again' >&2
  problem=''
  exit 0
fi
touch "$HERE/checked"

release="$WANTED"
if [ -z "$WANTED" ]; then
  have="$(cat "$HERE/version" 2> /dev/null || echo v0.0.0)"
  release="$(copy tag --list --sort=-v:refname | grep -Ex 'v[0-9]+\.[0-9]+\.[0-9]+' | head -n 1)" || true
  release="${release:-v0.0.0}"
  newest="$(printf '%s\n' "${have%%-*}" "$release" | tr -d v | sort -t . -k 1,1n -k 2,2n -k 3,3n | tail -n 1)"
  if [ "v$newest" != "$release" ]; then
    # A candidate somebody asked for stays until the release it became.
    case "$have" in *-*) release="$have" ;; *) stop "The latest release is $release, older than $have here" ;; esac
  fi
  [ "$release" != v0.0.0 ] || stop 'There is no release yet'
fi

# The tag's own text has to name it, so that an old release can't pose as a later one.
[ "$(copy cat-file -t "refs/tags/$release" 2> /dev/null)" = tag ] || stop "$release is not signed"
copy cat-file tag "refs/tags/$release" | sed '/^$/q' | grep -Fqx "tag $release" ||
  stop "$release is another tag, renamed"
printf 'owner namespaces="git" %s\n' "$SIGNER" > "$HERE/signers"
copy -c gpg.ssh.program=ssh-keygen -c gpg.ssh.allowedSignersFile="$HERE/signers" \
  verify-tag "$release" 2> /dev/null || stop "$release is not signed by the owner's key"

work="$(mktemp -d)"
copy archive "refs/tags/$release" .agents | tar -x -f - -C "$work"
python3 -I "$work/.agents/setup/install.py" "$release" || stop "$release could not be installed in full"

problem=''
command -v launchctl > /dev/null || exit 0
if ! launchctl print "gui/$(id -u)/$NAME" > /dev/null 2>&1; then
  mkdir -p "$(dirname "$JOB")"
  cat > "$JOB" << PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$NAME</string>
  <key>ProgramArguments</key><array><string>/bin/sh</string><string>$HERE/setup.sh</string></array>
  <key>StartCalendarInterval</key>
  <dict><key>Hour</key><integer>9</integer><key>Minute</key><integer>0</integer></dict>
  <key>StandardOutPath</key><string>$HERE/setup.log</string>
  <key>StandardErrorPath</key><string>$HERE/setup.log</string>
</dict>
</plist>
PLIST
  launchctl bootstrap "gui/$(id -u)" "$JOB" || stop 'The daily run could not be scheduled'
fi
