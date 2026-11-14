#!/bin/sh
# shot.sh NAME : stick screenshot -> stick/NAME.jpg (640px)
export MSYS_NO_PATHCONV=1
D=/c/Users/Lo/GhostTv/kodi-fix/stick
adb -s 192.168.2.14:5555 exec-out screencap -p > "$D/$1.png"
python -I -c "
from PIL import Image; import sys
im=Image.open(sys.argv[1]).convert('RGB'); im.thumbnail((640,360)); im.save(sys.argv[2],quality=55)" "$(cygpath -w $D/$1.png)" "$(cygpath -w $D/$1.jpg)"
rm -f "$D/$1.png"
