"""Kodi JSON-RPC helper for the Arctic Fuse 2 startup fix.
usage:
  kodi.py IP addons            -> version/enabled of the AF2 stack
  kodi.py IP log OUTDIR        -> download kodi.log + kodi.old.log
  kodi.py IP get SPECIALPATH OUT
  kodi.py IP rpc METHOD JSON
Login comes from env KODI_AUTH (user:pass)."""
import base64, json, os, sys, urllib.parse, urllib.request

STACK = ["skin.arctic.fuse.2", "script.skinvariables", "script.module.jurialmunkey",
         "script.texturemaker", "plugin.video.themoviedb.helper", "repository.jurialmunkey",
         "script.module.pil", "script.module.requests", "script.module.infotagger"]


def _req(ip, path, body=None):
    r = urllib.request.Request(f"http://{ip}:8080/{path}", body,
                               {"Content-Type": "application/json"})
    auth = os.environ.get("KODI_AUTH")
    if auth:
        r.add_header("Authorization", "Basic " + base64.b64encode(auth.encode()).decode())
    return urllib.request.urlopen(r, timeout=20)


def rpc(ip, method, params=None):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method,
                       "params": params or {}}).encode()
    with _req(ip, "jsonrpc", body) as r:
        return json.loads(r.read())


def get(ip, special, out):
    res = rpc(ip, "Files.PrepareDownload", {"path": special})
    if "result" not in res:
        print("FAIL", special, res.get("error"))
        return False
    with _req(ip, res["result"]["details"]["path"]) as r, open(out, "wb") as f:
        f.write(r.read())
    print("got", special, os.path.getsize(out), "bytes")
    return True


def backup(ip, special, outdir, skip=(".db", ".db-journal")):
    """Copy a special:// folder tree to outdir (needs a video source above it)."""
    res = rpc(ip, "Files.GetDirectory", {"directory": special, "media": "files"})
    n = 0
    for f in res.get("result", {}).get("files") or []:
        name = f["file"].rstrip("/").split("/")[-1]
        if f["filetype"] == "directory":
            n += backup(ip, f["file"], os.path.join(outdir, name), skip)
        elif not name.endswith(skip):
            os.makedirs(outdir, exist_ok=True)
            res2 = rpc(ip, "Files.PrepareDownload", {"path": f["file"]})
            with _req(ip, res2["result"]["details"]["path"]) as r, open(os.path.join(outdir, name), "wb") as fh:
                fh.write(r.read())
            n += 1
    return n


def addons(ip):
    for a in STACK:
        res = rpc(ip, "Addons.GetAddonDetails",
                  {"addonid": a, "properties": ["version", "enabled", "broken"]})
        d = res.get("result", {}).get("addon")
        print(f"{a:34} " + (f"{d['version']:10} enabled={d['enabled']} broken={d['broken']}"
                            if d else "NOT INSTALLED"))


if __name__ == "__main__":
    ip, cmd = sys.argv[1], sys.argv[2]
    if cmd == "addons":
        addons(ip)
    elif cmd == "log":
        os.makedirs(sys.argv[3], exist_ok=True)
        for n in ("kodi.log", "kodi.old.log"):
            get(ip, f"special://logpath/{n}", os.path.join(sys.argv[3], n))
    elif cmd == "get":
        get(ip, sys.argv[3], sys.argv[4])
    elif cmd == "rpc":
        out = json.dumps(rpc(ip, sys.argv[3], json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}))
        print(out if os.environ.get("KODI_FULL") else out[:4000])
