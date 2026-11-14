"""GUI driving over JSON-RPC (any Kodi, incl. Xbox).
  gui.py IP addsource PATH        -> add a video source (no content type)
  gui.py IP state                 -> window / focused control / item
Login from env KODI_AUTH."""
import sys, time
from kodi import rpc


def state(ip):
    r = rpc(ip, "XBMC.GetInfoLabels", {"labels": [
        "System.CurrentWindow", "System.CurrentControl", "ListItem.Label"]})["result"]
    return r["System.CurrentWindow"], r["System.CurrentControl"], r["ListItem.Label"]


def press(ip, method, wait=0.8, **params):
    rpc(ip, method, params)
    time.sleep(wait)
    return state(ip)


def wait_window(ip, name, tries=10):
    for _ in range(tries):
        if state(ip)[0] == name:
            return True
        time.sleep(0.7)
    raise SystemExit(f"FAIL window {name!r} not reached, now {state(ip)}")


def focus(ip, target, key="Input.Down", tries=60):
    """Press key until the focused list item label contains target."""
    for _ in range(tries):
        _, control, item = state(ip)
        if target.lower() in (control if "[" not in control else item).lower():
            return True
        press(ip, key, 0.4)
    raise SystemExit(f"FAIL focus {target!r}, now {state(ip)}")


def addsource(ip, path):
    have = rpc(ip, "Files.GetSources", {"media": "video"})["result"].get("sources", [])
    if any(s["file"] == path for s in have):
        print("already there", path)
        return
    rpc(ip, "GUI.ActivateWindow", {"window": "videos", "parameters": ["sources://video/"]})
    wait_window(ip, "Videos")
    press(ip, "Input.Up")
    for _ in range(len(have) + 3):
        if state(ip)[2] == "Add videos...":
            break
        press(ip, "Input.Right")
    else:
        raise SystemExit(f"FAIL no Add videos tile, now {state(ip)}")
    press(ip, "Input.Select", 2)
    wait_window(ip, "Media source")
    press(ip, "Input.Left")                 # off the browse icon, onto the path row
    press(ip, "Input.Select", 1.5)          # path row -> keyboard
    wait_window(ip, "Virtual keyboard")
    press(ip, "Input.SendText", 2, text=path, done=True)
    wait_window(ip, "Media source")
    for _ in range(4):
        if press(ip, "Input.Down")[1] == "Apply":
            break
    press(ip, "Input.Select", 2)
    if state(ip)[0] == "Content settings":
        press(ip, "Input.Back", 2)
    have = rpc(ip, "Files.GetSources", {"media": "video"})["result"].get("sources", [])
    ok = any(s["file"] == path for s in have)
    print("OK" if ok else "FAIL", "source", path, [s["file"] for s in have])


if __name__ == "__main__":
    ip, cmd = sys.argv[1], sys.argv[2]
    if cmd == "addsource":
        addsource(ip, sys.argv[3])
    elif cmd == "state":
        print(state(ip))
    elif cmd == "focus":            # gui.py IP focus LABEL [Input.Down|Input.Right]
        focus(ip, sys.argv[3], *sys.argv[4:5])
        print(state(ip))
    elif cmd == "key":              # gui.py IP key Input.Select [Input.Back ...]
        for k in sys.argv[3:]:
            print(k, press(ip, k, 1.5))
