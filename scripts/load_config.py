#!/usr/bin/env python3
"""config/ayarlar.json dosyasini okuyup derleme icin ortam degiskenlerini uretir.

rdgen'in generate_custom_client() mantiginin yerel karsiligi: rdgen sunucusu
yerine ayarlar dogrudan repodan okunur, resimler assets/ klasorunden alinir.
Cikti: GITHUB_ENV dosyasina KEY=VALUE satirlari.
"""
import base64
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def truthy(v):
    if isinstance(v, bool):
        return v
    return str(v).strip().lower() in ("on", "true", "yes", "1", "y")


def norm_hex(v):
    s = (v or "").strip().lstrip("#").upper()
    return s if re.fullmatch(r"[0-9A-F]{6}", s) else ""


def build(p):
    server = p.get("serverIP") or "rs-ny.rustdesk.com"
    server_port = str(p.get("serverPort") or "21116")
    key = p.get("key") or "OeVuKk5nlHiXp+APNn0Y3pC1Iwpwn44JGqrQCsWqmBw="
    api_server = p.get("apiServer") or server + ":21114"
    url_link = (p.get("urlLink") or "https://rustdesk.com").rstrip("/")
    download_link = p.get("downloadLink") or "https://rustdesk.com/download"
    direction = p.get("direction", "both")
    appname_display = p.get("appname") or "rustdesk"
    appname = re.sub(r"[:|\\/]", "", appname_display).replace(" ", "")
    if not appname.isascii() or appname.lower() == "rustdesk":
        appname = "rustdesk"
    filename = p.get("exename") or "rustdesk"
    if filename.isascii():
        filename = re.sub(r"[^\w\s-]", "_", filename).strip().replace(" ", "_")
    else:
        filename = "rustdesk"
    compname = (p.get("compname") or "Purslane Ltd").replace("&", "\\&")
    perm_pass = p.get("permanentPassword", "")
    theme = p.get("theme", "system")
    theme_d_or_o = p.get("themeDorO", "default")
    ptype = p.get("permissionsType", "custom")

    def flag(name, default):
        return truthy(p[name]) if name in p else default

    perms = {
        "enableKeyboard": flag("enableKeyboard", True),
        "enableClipboard": flag("enableClipboard", True),
        "enableFileTransfer": flag("enableFileTransfer", True),
        "enableAudio": flag("enableAudio", True),
        "enableTCP": flag("enableTCP", True),
        "enableRemoteRestart": flag("enableRemoteRestart", True),
        "enableRecording": flag("enableRecording", True),
        "enableBlockingInput": flag("enableBlockingInput", True),
        "enableRemoteModi": flag("enableRemoteModi", False),
        "enablePrinter": flag("enablePrinter", True),
        "enableCamera": flag("enableCamera", True),
        "enableTerminal": flag("enableTerminal", True),
    }
    if ptype in ("full", "view"):
        perms = {k: ptype == "full" for k in perms}

    c = {}
    if direction != "both":
        c["conn-type"] = direction
    if p.get("installation") == "installationN":
        c["disable-installation"] = "Y"
    if p.get("settings") == "settingsN":
        c["disable-settings"] = "Y"
    if appname != "rustdesk":
        c["app-name"] = appname_display
    c["override-settings"] = {}
    c["default-settings"] = {}
    o = c["override-settings"]
    o["hide-powered-by-me"] = "Y"
    if perm_pass:
        c["password"] = perm_pass
    if theme != "system":
        target = c["override-settings"] if theme_d_or_o == "override" else c["default-settings"]
        target["theme"] = theme
    o["enable-lan-discovery"] = "N" if flag("denyLan", False) else "Y"
    o["allow-auto-disconnect"] = "Y" if flag("autoClose", False) else "N"
    o["access-mode"] = ptype
    yn = lambda b: "Y" if b else "N"
    o["enable-keyboard"] = yn(perms["enableKeyboard"])
    o["enable-clipboard"] = yn(perms["enableClipboard"])
    o["enable-file-transfer"] = yn(perms["enableFileTransfer"])
    o["enable-audio"] = yn(perms["enableAudio"])
    o["enable-tunnel"] = yn(perms["enableTCP"])
    o["enable-remote-restart"] = yn(perms["enableRemoteRestart"])
    o["enable-record-session"] = yn(perms["enableRecording"])
    o["enable-block-input"] = yn(perms["enableBlockingInput"])
    o["allow-remote-config-modification"] = yn(perms["enableRemoteModi"])
    # Bagli teknisyen karsi taraftaki baglanti penceresine (Kabul vb.) tiklayabilsin
    o["allow-remote-cm-modification"] = "Y"
    o["direct-server"] = yn(flag("enableDirectIP", False))
    o["verification-method"] = "use-permanent-password" if perm_pass else "use-both-passwords"
    hidecm = bool(flag("hidecm", False) and perm_pass)
    o["approve-mode"] = "password" if hidecm else p.get("passApproveMode", "password-click")
    o["allow-hide-cm"] = yn(hidecm)
    o["allow-remove-wallpaper"] = yn(flag("removeWallpaper", True))
    o["enable-remote-printer"] = yn(perms["enablePrinter"])
    o["enable-camera"] = yn(perms["enableCamera"])
    o["enable-terminal"] = yn(perms["enableTerminal"])
    if direction == "incoming":
        o["custom-rendezvous-server"] = server
        o["api-server"] = api_server

    hard = {"conn-type", "password", "salt", "app-name", "disable-installation",
            "disable-settings", "disable-tcp-listen", "disable-ab", "disable-account"}
    for field, target in (("defaultManual", c["default-settings"]), ("overrideManual", o)):
        for line in (p.get(field) or "").splitlines():
            if "=" in line:
                k, v = (s.strip() for s in line.split("=", 1))
                (c if k in hard else target)[k] = v

    custom = base64.b64encode(json.dumps(c).encode("ascii")).decode("ascii")

    def asset(name):
        return "true" if os.path.isfile(os.path.join(ROOT, "assets", name)) else "false"

    update_key = p.get("update_public_key", "")
    remove_notif = flag("removeNewVersionNotif", False) and not update_key
    return {
        "server": server, "serverPort": server_port, "key": key,
        "apiServer": api_server, "custom": custom, "appname": appname,
        "urlLink": url_link, "downloadLink": download_link,
        "compname": compname, "filename": filename,
        "themeColor": norm_hex(p.get("themeColor")),
        "themeSurfaceLight": norm_hex(p.get("themeSurfaceLight")),
        "themeSurfaceDark": norm_hex(p.get("themeSurfaceDark")),
        "themeMeColor": norm_hex(p.get("themeMeColor")),
        "delayFix": "true" if flag("delayFix", True) else "false",
        "xOffline": "true" if flag("xOffline", False) else "false",
        "removeNewVersionNotif": "true" if remove_notif else "false",
        "update_public_key": update_key,
        "has_icon": asset("icon.png"), "has_logo": asset("logo.png"),
        "has_privacy": asset("privacy.png"),
        "config_version": p.get("version", ""),
        "androidappid": p.get("androidappid") or "com.carriez.flutter_hbb",
        "hidecm": "true" if hidecm else "false",
    }


def main():
    cfg = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "config", "ayarlar.json")
    with open(cfg, encoding="utf-8") as f:
        env = build(json.load(f))
    out = os.environ.get("GITHUB_ENV")
    lines = "".join(f"{k}={v}\n" for k, v in env.items())
    if out:
        with open(out, "a", encoding="utf-8") as f:
            f.write(lines)
    print(lines)
    print("custom.txt:", base64.b64decode(env["custom"]).decode())


if __name__ == "__main__":
    main()
