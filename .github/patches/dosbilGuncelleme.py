#!/usr/bin/env python3
"""Dosbil: programin guncelleme kontrolu bizim GitHub linkimize baksin.

Surum: <RustDesk surumu>.<bizim numaramiz>, ornek 1.5.5.0. Bizim numara her
yayinda kendiliginden artar, RustDesk surumu degisince 0'dan baslar.
Yayindaki surum-<platform>.json daha yeni bir derlemeyse Guncelle butonu cikar,
buton o platformun sabit indirme linkini acar.
RustDesk kaynak klasorunde calistirilir."""
import json, os, re, sys, time, urllib.error, urllib.request

LINK = "https://github.com/onselozden/Dosbil-Destek-Indir/releases/latest/download/"
DOSYA = {
    "win64": "DosbilDestek-Kurulum.exe",
    "win32": "DosbilDestek-Kurulum-32bit.exe",
    "macos": "DosbilDestek-macOS.dmg",
    "android": "DosbilDestek.apk",
}


def yayindaki(url):
    for i in range(5):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None  # ilk yayin
            hata = e
        except Exception as e:
            hata = e
        time.sleep(5 * (i + 1))
    sys.exit(f"dosbilGuncelleme: {url} okunamadi: {hata}")


def yeni_surum(rustdesk, eski):
    """eski: yayindaki json ya da None"""
    if eski:
        taban, _, no = str(eski.get("surum", "")).rpartition(".")
        if taban == rustdesk and no.isdigit():
            return f"{rustdesk}.{int(no) + 1}"
    return f"{rustdesk}.0"


def degistir(yol, ciftler):
    s = open(yol, encoding="utf-8", newline="").read()
    crlf = "\r\n" in s
    s = s.replace("\r\n", "\n")
    for eski, yeni, adet in ciftler:
        if s.count(eski) != adet:
            sys.exit(f"dosbilGuncelleme: {yol}: {adet} bekleniyordu, {s.count(eski)} bulundu:\n{eski}")
        s = s.replace(eski, yeni)
    if crlf:
        s = s.replace("\n", "\r\n")
    open(yol, "w", encoding="utf-8", newline="").write(s)
    print("tamam:", yol)


def yama(surum, derleme, surum_url, link):
    s = open("src/common.rs", encoding="utf-8").read().replace("\r\n", "\n")
    m = re.search(r"fn process_software_update_check_response\(bytes: Bytes\) -> ResultType<\(\)> \{\n.*?\n\}\n", s, re.S)
    if not m:
        sys.exit("dosbilGuncelleme: process_software_update_check_response bulunamadi")
    islev = '''fn process_software_update_check_response(bytes: Bytes) -> ResultType<()> {
    let resp: serde_json::Value = serde_json::from_slice(&bytes)?;
    let derleme = resp["derleme"].as_u64().unwrap_or(0);
    let surum = resp["surum"].as_str().unwrap_or_default();
    if derleme > DOSBIL_DERLEME && !surum.is_empty() {
        // get_new_version() son parcayi surum olarak gosterir
        let response_url = format!("https://github.com/onselozden/Dosbil-Destek-Indir/{}", surum);
        *SOFTWARE_UPDATE_URL.lock().unwrap() = response_url.clone();
        #[cfg(feature = "flutter")]
        {
            let mut m = HashMap::new();
            m.insert("name", "check_software_update_finish");
            m.insert("url", &response_url);
            if let Ok(data) = serde_json::to_string(&m) {
                let _ = crate::flutter::push_global_event(crate::flutter::APP_TYPE_MAIN, data);
            }
        }
    } else {
        clear_software_update_url();
    }
    Ok(())
}
'''
    sabit = f'''pub const DOSBIL_SURUM: &str = "{surum}";
const DOSBIL_DERLEME: u64 = {derleme};
const DOSBIL_SURUM_URL: &str = "{surum_url}";

'''
    degistir("src/common.rs", [
        (m.group(0), sabit + islev, 1),
        ("pub fn check_software_update() {\n    if is_custom_client() {\n        return;\n    }\n",
         "pub fn check_software_update() {\n", 1),
        ("    let (request, url) =\n        hbb_common::version_check_request(hbb_common::VER_TYPE_RUSTDESK_CLIENT.to_string());\n",
         "    let url = DOSBIL_SURUM_URL.to_owned();\n", 1),
        ("client.post(&url).json(&request).send()", "client.get(&url).send()", 2),
    ])
    degistir("src/ui_interface.rs", [
        ("pub fn get_version() -> String {\n    crate::VERSION.to_owned()\n",
         "pub fn get_version() -> String {\n    crate::common::DOSBIL_SURUM.to_owned()\n", 1)])
    # RustDesk'in kendi kendine guncelleyicisi bizim programin ustune resmi surumu kurmasin
    degistir("src/updater.rs", [
        ("if !(manually || config::Config::get_bool_option(keys::OPTION_ALLOW_AUTO_UPDATE)) {",
         "if crate::is_custom_client()\n        || !(manually || config::Config::get_bool_option(keys::OPTION_ALLOW_AUTO_UPDATE))\n    {", 1)])
    degistir("flutter/lib/common.dart", [
        ("void checkUpdate() {\n  if (!isWeb) {\n    if (!bind.isCustomClient()) {\n",
         "void checkUpdate() {\n  if (!isWeb) {\n    {\n", 1),
        # Pencere kapatilinca program arka planda acik kalir: yalniz acilista degil, 30 dakikada bir de bak
        ("      Timer(const Duration(seconds: 1), () async {\n        bind.mainGetSoftwareUpdateUrl();\n      });\n",
         "      Timer(const Duration(seconds: 1), () async {\n        bind.mainGetSoftwareUpdateUrl();\n      });\n"
         "      Timer.periodic(const Duration(minutes: 30), (_) async {\n        bind.mainGetSoftwareUpdateUrl();\n      });\n", 1),
        # Ilk acilis (kayitli pencere boyutu yok): dar pencere, yalniz kimlik ve parola gorunur.
        # Kullanici genisletirse o boyut hatirlanir.
        ("        if (isWindows || isLinux) {\n          await windowManager.center();\n",
         "        if (isWindows || isLinux) {\n          if (isWindows) {\n            await windowManager.setSize(const Size(216, 428));\n          }\n          await windowManager.center();\n", 1)])
    degistir("flutter/lib/desktop/pages/desktop_home_page.dart", [
        ("    if (!bind.isCustomClient() &&\n        updateUrl.isNotEmpty &&\n        !isCardClosed &&\n        bind.mainUriPrefixSync().contains('rustdesk')) {\n",
         "    if (updateUrl.isNotEmpty && !isCardClosed) {\n", 1),
        ("      if (isToUpdate) {\n        onPressed = () {\n          handleUpdate(updateUrl);\n        };\n      }\n", "", 1),
        ("          closeButton: true,\n          help: isToUpdate ? 'Changelog' : null,\n          link: isToUpdate\n              ? 'https://github.com/rustdesk/rustdesk/releases/tag/${bind.mainGetNewVersion()}'\n              : null);\n",
         "          closeButton: true);\n", 1),
        ("https://rustdesk.com/download", link, 1)])
    degistir("flutter/lib/mobile/pages/connection_page.dart", [
        ("if (!bind.isCustomClient() && !isIOS)", "if (!isIOS)", 1),
        ("https://rustdesk.com/download", link, 1)])
    degistir("src/ui/index.tis", [
        ("            {is_custom_client\n                ? <div style=", "            {false\n                ? <div style=", 1),
        ("https://rustdesk.com/download", link, 1)])


def main():
    platform = sys.argv[1]
    rustdesk = os.environ["VERSION"]
    derleme = int(os.environ["GITHUB_RUN_ID"])
    surum_url = f"{LINK}surum-{platform}.json"
    surum = yeni_surum(rustdesk, yayindaki(surum_url))
    yama(surum, derleme, surum_url, LINK + DOSYA[platform])
    os.makedirs("dosbil-surum", exist_ok=True)
    with open(f"dosbil-surum/surum-{platform}.json", "w", encoding="utf-8") as f:
        json.dump({"surum": surum, "derleme": derleme}, f)
    with open(os.environ["GITHUB_ENV"], "a", encoding="utf-8") as f:
        f.write(f"DOSBIL_SURUM={surum}\n")
    print("Dosbil surumu:", surum)


if __name__ == "__main__":
    main()
