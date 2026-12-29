#!/bin/sh
# waits for the final still that is queued in ../render/turn.sh big, then puts it into the site
cd "$(dirname "$0")"; until [ -s out/still.npy ]; do sleep 10; done; sleep 5; python3 -W ignore post.py still
