#!/bin/sh
# setup_laptop.sh: make one checkout of this repository the shared session on a laptop.
# Safe to run again. It clones or pulls, turns on the commit check, creates the private
# folders that git ignores, and links ~/cage to the checkout. It edits no agent's own
# configuration: the line to add there is printed at the end.
#
#   sh tools/setup_laptop.sh                 default place: ~/Py14aK_repos/<repository>
#   CAGE_DIR=/some/path sh tools/setup_laptop.sh
set -eu

REPO_URL="https://github.com/Py14aK/hell-in-a-an-ai-cage-november-2026.git"
DEST="${CAGE_DIR:-$HOME/Py14aK_repos/hell-in-a-an-ai-cage-november-2026}"
LINK="$HOME/cage"

if [ -d "$DEST/.git" ]; then
    git -C "$DEST" pull --ff-only
else
    mkdir -p "$(dirname "$DEST")"
    git clone "$REPO_URL" "$DEST"
fi

if [ ! -f "$DEST/tools/hub.py" ]; then
    echo "STOP: $DEST has no tools/hub.py yet. Merge the hub pull request, then run this again." >&2
    exit 1
fi

git -C "$DEST" config core.hooksPath .githooks

for agent in claude chatgpt grok gemini copilot me; do
    mkdir -p "$DEST/private/$agent"
done

if [ -L "$LINK" ] || [ ! -e "$LINK" ]; then
    ln -sfn "$DEST" "$LINK"
else
    echo "NOTE: $LINK exists and is not a link. Left alone." >&2
fi

python3 -I "$DEST/tools/hub.py" check
python3 -I "$DEST/tools/hub.py" status

echo
echo "Shared session: $LINK -> $DEST"
echo "Start every agent in that folder. To reach it from anywhere, add this one line to an"
echo "agent's own global rules file (this script does not touch those files):"
echo "  Shared agent session: ~/cage. Read ~/cage/AGENTS.md first and log every attempt with ~/cage/tools/hub.py."
