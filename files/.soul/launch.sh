#!/bin/sh
found=""
for one in python3 python "py -3"; do
    if [ -z "$found" ] && $one -c \
            "import sys; sys.exit(sys.version_info < (3, 9))" \
            >/dev/null 2>&1; then
        found="$one"
    fi
done
if [ -z "$found" ]; then
    echo "launch: no Python 3.9 or newer runs here as python3, python" \
         "or py -3. On Windows, turn off the two Python entries under" \
         "App execution aliases, or install Python." >&2
    exit 1
fi
PYTHONUTF8=1
export PYTHONUTF8
exec $found "$@"
