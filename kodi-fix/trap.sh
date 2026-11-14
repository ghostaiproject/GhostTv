#!/bin/sh
# trap.sh HOURS : watch the stick; when Kodi's search window opens without us, save evidence
export MSYS_NO_PATHCONV=1 KODI_AUTH=kodi:kodi PYTHONPATH=.
cd /c/Users/Lo/GhostTv/kodi-fix
I=192.168.2.14
OUT=stick/trap; mkdir -p $OUT
end=$(( $(date +%s) + ${1:-8} * 3600 ))
prev=""
while [ "$(date +%s)" -lt "$end" ]; do
  w=$(python kodi.py $I rpc XBMC.GetInfoLabels '{"labels":["System.CurrentWindow","Window.Property(xmlfile)"]}' 2>/dev/null \
      | python -c "import json,sys;r=json.load(sys.stdin)['result'];print(r['Window.Property(xmlfile)'] or r['System.CurrentWindow'])" 2>/dev/null)
  case "$w" in
    *Search*|*1105*|*1185*)
      if [ "$prev" != "$w" ]; then
        t=$(date +%H%M%S); d=$OUT/$t; mkdir -p $d
        adb -s $I:5555 logcat -d -v time > $d/logcat.txt 2>/dev/null
        adb -s $I:5555 shell dumpsys hdmi_control > $d/cec.txt 2>/dev/null
        python kodi.py $I log $d >/dev/null 2>&1
        keys=$(grep -c "remote_perf.*ViewRootImpl.*org.xbmc.kodi" $d/logcat.txt)
        last=$(grep "remote_perf.*ViewRootImpl.*org.xbmc.kodi" $d/logcat.txt | tail -1 | cut -c1-18)
        echo "$t search opened ($w) | key events in buffer: $keys | last key at: ${last:-none}" | tee -a $OUT/hits.txt
      fi ;;
  esac
  prev="$w"
  sleep 2
done
echo "trap ended $(date +%H:%M)" >> $OUT/hits.txt
