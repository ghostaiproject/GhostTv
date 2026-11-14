# GhostTv handoff

## LATEST (2026-11-14): Kodi Arctic Fuse 2 startup hang
- Devices: Fire Stick 192.168.2.14 (adb + Kodi 21.3 Omega, ARM32), Xbox One X 192.168.2.15 (Kodi UWP 21.2, JSON-RPC only). Web login on both = Kodi default. .17 = another Amazon device with Kodi (left alone), .16 = Samsung TV.
- Symptom: "Skin Variables – Formatting content… 75%" toast never closes at startup. Not the Kodi 22 Piers crash (both on Omega).
- Cause: AF2's main menu include (`script-skinvariables-generator-includes-…xml`) was stale since Nov 8 (Xbox) / Nov 9 (stick). Every start retried the rebuild mid-startup, raced the textures build + ReloadSkin, and hung at 75% (no traceback). Both devices share one Kodi profile (kodiprofile-8c34…), so both broke the same way.
- Fix: one forced clean rebuild per device (`route=action=buildtemplate&force&no_reload=true`): stick 3.2 s, Xbox 10.9 s, both 75% → Done. Stick: TMDbHelper 6.15.6 → 6.21.5 (auto-update was pinned off; installed via Add-ons > Available updates). Rest already latest (skin 2.12.12, skinvariables 2.2.16, jurialmunkey 0.2.37, texturemaker 0.2.11).
- Verified: stick passed 2 restarts (force-stop + monkey): 75% → Done in 0.2 s, Home active, no tracebacks.
- NOT verified: Xbox restart (user deferred). Xbox repository.jurialmunkey stays 3.5 (AF2 info dialog muddled the update; repo pointer only).
- Xbox log noise (not the cause): UWP sandbox breaks subprocess/ctypes (versioncheck, upnext, daddylive); TMDbHelper 6.21.5 cron thread dies on `Path.resolve()` Access denied (collections only).
- Backup: `kodi-fix/stick/backup-20261114-0617/` (local only, git-ignored): skinvariables nodes, AF2 settings.xml, texturemaker. Kodi won't serve guisettings.xml/sources.xml (untouched).
- Search pop-up (stick, idle): AF2 opens Search only on a click of its Search button → phantom Select. CEC ruled out (no key messages from the TV in 24 h); SEARCH key does nothing. Trap `trap.sh` runs 10 h from 07:00: each pop saves logcat/CEC/Kodi log to `kodi-fix/stick/trap/<time>/`; hits.txt shows key events (remote/Alexa) vs 0 (network/script). 070223 hit = test.

## Open
- User restarts Kodi on the Xbox → `python kodi.py 192.168.2.15 log xbox/logs/runN`, look for "Skin Variables - Done".
- Read `kodi-fix/stick/trap/hits.txt` after the next pop-up; fix by source.
- Cleanup: temporary video sources `special://logpath/` (stick + Xbox) and `special://profile/` (stick); TMDbHelper `blur_v3` cache ~800 MB on the stick (safe to clear).
- Ideas: Projectivy tile long-press unreachable over adb; Projectivy backup file could store the layout.

## Project
- Fire Stick 4K Max (2nd gen), Fire OS 8.1.8.5, 32-bit, API 30, ADB over Wi-Fi authorized. Samsung TU690T paired (token local).
- Rule: Claude does every step over adb / samsung.py / Kodi JSON-RPC; user only does security grants (Fire OS hides 3rd-party accessibility toggles) and on-TV Allow prompts.
- HDMI drop on Netflix/Prime fixed TV-side (Input Signal Plus / Anynet+); stick CEC on.
- Debloat groups track/shop/unused/recs/extra applied (32 apps; prism kept, Appstore needs it). UX preset: animations 0.5x, ad tracking limited, usage data off.
- Projectivy Launcher 4.72 = home (accessibility override). Watch row: Netflix, Prime, YouTube, Crave, Fibe TV, Tou.tv, TVA+, Plex, Kodi. Updates: github.com/spocky/miproja1/releases.
- Public tuto `docs/TUTO.md`, `docs/DESIGN.md`, v1.0.0 release zip.

## How it works
- `firetv.ps1` (info, go, run, ui, debloat, restore, ux, access); `samsung.py`; screen maps + macros in `skill/nav/`.
- Kodi tools in `kodi-fix/` (env KODI_AUTH=user:pass, PYTHONPATH=.):
  - `kodi.py IP addons|log DIR|get PATH OUT|rpc METHOD JSON`; `backup()` copies a special:// tree.
  - `gui.py IP state|focus LABEL [key]|key …|addsource PATH` (GUI over JSON-RPC; works on the Xbox).
  - Fire OS 8 hides Android/data from adb → read Kodi files via web VFS after adding a video source above them.
  - Any Kodi builtin: serve `{"actions":[...]}` over http from the PC, call `Files.GetDirectory plugin://script.skinvariables/?info=run_executebuiltin&&http://PC:8765/x.json` ("route=…" runs skinvariables routes). JSON-RPC can't open custom window ids.
  - `restart_check.sh RUN`, `shot.sh NAME` (640px), `trap.sh HOURS`. Fire OS logcat `remote_perf` lines = keys reaching Kodi.

## History
- 1.0.0: stick debloat, UX preset, Projectivy, public tuto + release zip.
- 2026-11-14: Kodi AF2 startup hang fixed (stick verified, Xbox rebuilt); search pop-up trap.
