#!/bin/sh
# restart_check.sh RUNNAME : force-stop + start Kodi on the stick, wait, report startup result
export MSYS_NO_PATHCONV=1 KODI_AUTH=kodi:kodi PYTHONPATH=.
cd /c/Users/Lo/GhostTv/kodi-fix
I=192.168.2.14
adb -s $I:5555 shell am force-stop org.xbmc.kodi
adb -s $I:5555 shell monkey -p org.xbmc.kodi 1 >/dev/null 2>&1
for t in $(seq 1 24); do
  sleep 5
  python kodi.py $I rpc XBMC.GetInfoBooleans '{"booleans":["Window.IsActive(home)"]}' 2>/dev/null | grep -q '"Window.IsActive(home)": true' && break
done
sleep 45   # let both startup builds finish
python kodi.py $I log stick/logs/$1 >/dev/null
L=stick/logs/$1/kodi.log
echo "$1: start $(sed -n 2p $L | cut -c12-19) | 75%: $(grep -c 'Skin Variables - 75' $L) | Done: $(grep -c 'Skin Variables - Done' $L) | builds: $(grep 'update_xml:' $L | sed 's/.*update_xml: *//' | tr '\n' ' ')| tracebacks: $(grep -c Traceback $L)"
python kodi.py $I rpc XBMC.GetInfoBooleans '{"booleans":["Window.IsActive(home)","Window.IsActive(extendedprogressdialog)","Window.IsActive(progressdialog)"]}' | grep -o '{"Window.*}'
