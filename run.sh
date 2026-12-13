#!/bin/bash
set -e

IMAGE=projekt_ros2

cd "$(dirname "$0")"
docker build -t "$IMAGE" .

xhost +local: > /dev/null

ARGS=(
    --rm
    --net=host
    --ipc=host
    -e DISPLAY="$DISPLAY"
    -e QT_X11_NO_MITSHM=1
    -v /tmp/.X11-unix:/tmp/.X11-unix
)
[ -t 0 ] && ARGS+=(-it)
[ -e /dev/video0 ] && ARGS+=(--device /dev/video0)
[ -e /dev/dri ] && ARGS+=(--device /dev/dri)

exec docker run "${ARGS[@]}" "$IMAGE" "$@"
