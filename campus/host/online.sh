#!/bin/zsh
# ./online.sh [locked]   makes the copy anew and puts it at https://ajra-weds-tashfeen.pages.dev; open for everybody with the link, or "locked": behind the secret PASSWORD of the Pages project
set -e; here=${0:A:h}; cd "$here"; python3 build.py; [[ $1 == locked ]] || cd open
WRANGLER_SEND_METRICS=false ${WRANGLER:-npx wrangler@4.177.0} pages deploy "$here/site" --project-name ajra-weds-tashfeen --branch main --commit-dirty=true --commit-message "The site"
