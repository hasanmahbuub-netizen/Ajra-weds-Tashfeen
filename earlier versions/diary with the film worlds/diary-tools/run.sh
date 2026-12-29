#!/bin/sh
dir=$(cd "$(dirname "$0")" && pwd); scene=$1; shift
exec /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P "$dir/$scene" -- "$@" 2>&1 | grep -E "Error|error|line [0-9]|Time:.*Saving|Saved"
