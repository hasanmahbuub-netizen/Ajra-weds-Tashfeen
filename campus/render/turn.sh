#!/bin/zsh
# One Blender at a time in each lane, so the Mac stays usable:  ./turn.sh big|small <command ...>
# big = full renders, small = quick looks (640 px or less). It waits for its turn, then runs the command.
L="${0:a:h}/.turn_$1"; shift
while ! mkdir "$L" 2>/dev/null; do p=$(cat "$L/pid" 2>/dev/null); if [[ -n "$p" ]] && ! kill -0 $p 2>/dev/null; then rm -f "$L/pid"; rmdir "$L" 2>/dev/null; else sleep 3; fi; done
echo $$ > "$L/pid"; trap 'rm -f "$L/pid"; rmdir "$L"' EXIT INT TERM
"$@"
