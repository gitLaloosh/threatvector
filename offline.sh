#!/bin/bash
# Run a command with no network but this machine's own, as the calling user. Stops if the outside can still be reached.
exec sudo TV_PATH="$PATH" TV_PYFA="$PYFA_SRC" unshare -n bash -c '
ip link set lo up 2>/dev/null || python3 -c "import fcntl,socket,struct; fcntl.ioctl(socket.socket(), 0x8914, struct.pack(\"16sh\", b\"lo\", 0x41))" || { echo "offline.sh: the own network did not start"; exit 1; }
if timeout 5 bash -c "</dev/tcp/1.1.1.1/443" 2>/dev/null; then echo "offline.sh: the outside can still be reached"; exit 1; fi
u=$1; shift
exec setpriv --reuid "$(id -u "$u")" --regid "$(id -g "$u")" --init-groups env HOME="$(getent passwd "$u" | cut -d: -f6)" PATH="$TV_PATH" PYFA_SRC="$TV_PYFA" "$@"' bash "$(id -un)" "$@"
