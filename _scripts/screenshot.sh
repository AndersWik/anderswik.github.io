#!/bin/bash
# Take a screenshot of a game page in a headless Firefox, to check it
# without a browser window. JavaScript errors are written in red at the top.
#
#   _scripts/screenshot.sh <slug> <moves.js or -> <out.png> [width] [height]
#
#   _scripts/screenshot.sh mines - /tmp/mines.png
#   _scripts/screenshot.sh mines test.js /tmp/mines.png 560 1000
#
# moves.js is JavaScript that runs after the game has started, as with
# make-thumbnail.py --moves: it can use the game's own functions, set up a
# position, or run a test and write the result into the page.
#
# Set T for a longer wait than 90 seconds, for a slow test:
#
#   T=300 _scripts/screenshot.sh hnefatafl test.js /tmp/test.png
#
# Needs: Python 3 (with PyYAML), Firefox.
cd "$(dirname "$0")/.."
D=$(mktemp -d); mkdir $D/site; ln -s $PWD/css $D/site/css; ln -s $PWD/assets $D/site/assets
python3 - "$1" "$2" "$D/site/index.html" <<'PY'
import sys, importlib.util
from pathlib import Path
spec = importlib.util.spec_from_file_location("mt", "_scripts/make-thumbnail.py")
mt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mt)
moves = "" if sys.argv[2] == "-" else Path(sys.argv[2]).read_text()
catcher = '<script>window.errors=[];window.addEventListener("error",function(e){errors.push(e.message+" line "+e.lineno);});</script>'
report = '<script>setTimeout(function(){if(errors.length){var p=document.createElement("pre");p.style.cssText="position:fixed;top:0;left:0;right:0;background:#fff;color:red;z-index:99;white-space:pre-wrap";p.textContent=errors.join("\\n");document.body.appendChild(p);}},300);</script>'
html = mt.test_page(sys.argv[1], "try {\n" + moves + "\n} catch (e) { errors.push(String(e) + ' ' + e.stack); }")
html = html.replace("<head>", "<head>" + catcher, 1).replace("</body>", report + "</body>")
Path(sys.argv[3]).write_text(html)
PY
OUT=$(realpath -m "$3")
cd $D/site && (python3 -u -m http.server 0 --bind 127.0.0.1 > $D/log 2>&1 & echo $! > $D/pid); sleep 1
PORT=$(grep -o "port [0-9]*" $D/log | grep -o "[0-9]*")
timeout ${T:-90} firefox --headless --no-remote --profile "$D" --window-size ${4:-560},${5:-900} --screenshot "$OUT" http://127.0.0.1:$PORT/index.html >/dev/null 2>&1
kill $(cat $D/pid); rm -rf $D
