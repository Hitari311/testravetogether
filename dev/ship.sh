#!/bin/bash
# usage: ship.sh "message"
set -e
cd "$(dirname "$0")/.."
node -e "const h=require('fs').readFileSync('web/index.html','utf8');[...h.matchAll(/<script>([\s\S]*?)<\/script>/g)].forEach(m=>new Function(m[1]));console.log('ok')"
if grep -n '(?<[=!]' web/index.html; then echo 'lookbehind found'; exit 1; fi
cp web/index.html pc/app/index.html; cp web/index.html android/app/src/main/assets/index.html
git pull -q
git add -A
git commit -q -m "$1"
git -c push.negotiate=true push -q origin HEAD:main 2>&1 | grep -v "negotiation" || true
git log -1 --format='%h %s'
