#!/bin/bash
# Prepares /tmp/pt for the browser tests: test videos, a thumbnail, and a small local server (port 8765)
# that serves web/index.html (copied there by each test) and the videos with Range support.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
mkdir -p /tmp/pt
cp "$HERE/serve.js" /tmp/pt/serve.js
cd /tmp/pt
[ -f v.mp4 ] || ffmpeg -loglevel error -y -f lavfi -i testsrc=size=320x240:rate=25 -f lavfi -i sine=frequency=440 -t 40 -c:v libx264 -preset veryfast -pix_fmt yuv420p -c:a aac -movflags +faststart v.mp4
[ -f vlong.mp4 ] || ffmpeg -loglevel error -y -f lavfi -i testsrc=size=160x120:rate=10 -f lavfi -i sine=frequency=300 -t 150 -c:v libx264 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 32k -movflags +faststart vlong.mp4
[ -f v11.mp4 ] || ffmpeg -loglevel error -y -f lavfi -i testsrc=size=160x120:rate=5 -f lavfi -i sine=frequency=300 -t 660 -c:v libx264 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 24k -movflags +faststart v11.mp4
[ -f vmute.mp4 ] || ffmpeg -loglevel error -y -i v.mp4 -an -c copy vmute.mp4
[ -f vac3.mp4 ] || ffmpeg -loglevel error -y -i v.mp4 -c:v copy -c:a ac3 vac3.mp4
[ -f vac3.mkv ] || ffmpeg -loglevel error -y -i v.mp4 -c:v copy -c:a ac3 vac3.mkv
[ -f vhevc.mp4 ] || ffmpeg -loglevel error -y -i v.mp4 -c:v libx265 -preset ultrafast -tag:v hvc1 -c:a copy -x265-params log-level=error vhevc.mp4 || true
[ -f th.jpg ] || ffmpeg -loglevel error -y -f lavfi -i testsrc=size=320x180 -frames:v 1 th.jpg
if ! curl -s -o /dev/null http://localhost:8765/v.mp4; then (nohup node /tmp/pt/serve.js > /tmp/pt/serve.log 2>&1 &); sleep 1; fi
echo "ready: run e.g. python3 dev/tests/t_smoke.py"
