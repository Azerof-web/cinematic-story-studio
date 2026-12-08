#!/usr/bin/env bash
# Usage: bash setup.sh [alvaro.zip]
# A missing optional dependency must NOT abort the setup: report it and keep going, so the
# creator still gets a usable session on an offline or locked-down machine.
# NOTE: installs are system-wide (--break-system-packages) because the scripts run with
# "python3 -I", which ignores a per-user site-packages directory.
set -u
FAILED=0
say() { printf '%s\n' "$*"; }
need() { python3 -I -c "$1" >/dev/null 2>&1; }

try() { # try <label> <import-check> <pip-spec...>
  local label="$1" chk="$2"; shift 2
  if need "$chk"; then say "ok   $label"; return 0; fi
  if pip install --break-system-packages -q "$@" >/tmp/css_pip.log 2>&1; then
    say "ok   $label (installed)"
  else
    say "WARN $label unavailable: $(tail -1 /tmp/css_pip.log)"
    FAILED=1
  fi
}

if command -v ffmpeg >/dev/null; then
  say "ok   ffmpeg $(ffmpeg -version 2>/dev/null | head -1 | awk '{print $3}')"
else
  say "WARN ffmpeg missing: install ffmpeg >= 4.1 (alimiter, minterpolate and ebur128 peak are used)"
  FAILED=1
fi
if command -v ffprobe >/dev/null; then say "ok   ffprobe"; else say "WARN ffprobe missing"; FAILED=1; fi

try "numpy" "import numpy" numpy
try "scipy" "import scipy" scipy
try "pillow" "import PIL" pillow
try "pocketsphinx" "import pocketsphinx" pocketsphinx
try "faster-whisper (editing mode transcription; its model downloads on first use)" "import faster_whisper" faster-whisper
# cv2.saliency ships with opencv-contrib only. If plain opencv-python is installed, pip will
# not replace it cleanly: say so instead of letting the install fail silently.
if python3 -I -c "import cv2" >/dev/null 2>&1 && ! python3 -I -c "import cv2.saliency" >/dev/null 2>&1; then
  say "WARN cv2 is installed without contrib: run 'pip uninstall -y opencv-python opencv-python-headless' then rerun this script"
fi
try "opencv (with contrib)" "import cv2; cv2.saliency" opencv-contrib-python-headless

if [ -n "${1:-}" ]; then
  mkdir -p "$HOME/.fonts"
  # copy only the one expected font file out of the archive, by name
  if python3 -I - "$1" "$HOME/.fonts" <<'PY'
import sys, zipfile, os
z = zipfile.ZipFile(sys.argv[1])
m = [n for n in z.namelist() if os.path.basename(n) == "Alvaro-Condensed.otf" and not n.startswith("__MACOSX")]
if not m: sys.exit("Alvaro-Condensed.otf not found in the archive")
open(os.path.join(sys.argv[2], "Alvaro-Condensed.otf"), "wb").write(z.read(m[0]))
print('font installed: set project.json font to {"name":"Alvaro","file":"%s/Alvaro-Condensed.otf","size":148}' % sys.argv[2])
PY
  then
    fc-cache -f >/dev/null 2>&1 || true
  else
    say "WARN alvaro.zip could not be unpacked; carry on with a fallback font"
    FAILED=1
  fi
fi

for f in /usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf \
         "$HOME/.fonts/Alvaro-Condensed.otf" \
         /usr/share/fonts/truetype/liberation/LiberationSansNarrow-Regular.ttf; do
  [ -f "$f" ] && say "ok   font $(basename "$f") -> $f"
done
if ! ls /usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf >/dev/null 2>&1 \
   && [ ! -f "$HOME/.fonts/Alvaro-Condensed.otf" ]; then
  say "WARN Anton not found: captions fall back to a condensed system font (PROVISIONAL)"
fi

if [ "$FAILED" -eq 0 ]; then
  say "setup ok"
else
  say "setup finished with warnings (see above): the pipeline still runs, but some checks are degraded"
fi
exit 0
