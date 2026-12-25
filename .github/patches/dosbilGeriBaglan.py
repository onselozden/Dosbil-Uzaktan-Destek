#!/usr/bin/env python3
"""Dosbil: teknisyen uzaktaki bilgisayari yeniden baslatinca parola sorulmadan geri baglanilsin.

Baglanan taraf yeniden baslatmadan hemen once rastgele, uzun bir anahtar gonderir.
Karsi taraf (yalniz kurulu program, yeniden baslatma izni aciksa) anahtari, baglananin
kimligi ve son gecerlilik zamaniyla servis klasorune yazar. Bilgisayar acilinca ayni
kimlik bu anahtarla girebilir. 30 dakika sonra anahtar gecersizdir ve silinir.
RustDesk kaynak klasorunde calistirilir."""
import sys


def degistir(yol, ciftler):
    s = open(yol, encoding="utf-8", newline="").read()
    crlf = "\r\n" in s
    s = s.replace("\r\n", "\n")
    for eski, yeni in ciftler:
        if s.count(eski) != 1:
            sys.exit(f"dosbilGeriBaglan: {yol}: 1 bekleniyordu, {s.count(eski)} bulundu:\n{eski}")
        s = s.replace(eski, yeni)
    if crlf:
        s = s.replace("\n", "\r\n")
    open(yol, "w", encoding="utf-8", newline="").write(s)
    print("tamam:", yol)


degistir("libs/base/protos/message.proto", [
    ("    bool restart_remote_device = 14;\n",
     "    bool restart_remote_device = 14;\n    string dosbil_restart_token = 9001;\n"),
])

# --- Baglanan taraf
degistir("src/client.rs", [
    ("const RESTART_REMOTE_DEVICE_GRACE: Duration = Duration::from_secs(5 * 60);",
     "const RESTART_REMOTE_DEVICE_GRACE: Duration = Duration::from_secs(15 * 60);\n"
     "// Karsi tarafta 30 dakika gecerli, saat farkina pay birakmak icin burada 25\n"
     "const DOSBIL_TOKEN_VALID: Duration = Duration::from_secs(25 * 60);"),
    ("    restarting_remote_device: bool,\n",
     "    restarting_remote_device: bool,\n"
     "    dosbil_token_supported: bool,\n"
     "    dosbil_token: Option<(String, Instant)>,\n"),
    ("        self.features = pi.features.clone().into_option();\n        let serde = PeerInfoSerde {\n",
     "        self.features = pi.features.clone().into_option();\n"
     "        self.dosbil_token_supported =\n"
     "            serde_json::from_str::<serde_json::Value>(&pi.platform_additions)\n"
     "                .ok()\n"
     "                .and_then(|v| v.get(\"dosbil_restart_token\").and_then(|x| x.as_bool()))\n"
     "                .unwrap_or(false);\n"
     "        let serde = PeerInfoSerde {\n"),
    ("    pub fn mark_restarting_remote_device(&mut self) {\n",
     "    /// Yeniden baslatmadan once gonderilecek anahtar. Karsi taraf desteklemiyorsa None.\n"
     "    pub fn dosbil_new_token_msg(&mut self) -> Option<Message> {\n"
     "        self.dosbil_token = None;\n"
     "        if !self.dosbil_token_supported || self.conn_type != ConnType::DEFAULT_CONN {\n"
     "            return None;\n"
     "        }\n"
     "        let bytes: [u8; 32] = rand::random();\n"
     "        let token: String = bytes.iter().map(|b| format!(\"{:02x}\", b)).collect();\n"
     "        self.dosbil_token = Some((token.clone(), Instant::now()));\n"
     "        let mut misc = Misc::new();\n"
     "        misc.set_dosbil_restart_token(token);\n"
     "        let mut msg_out = Message::new();\n"
     "        msg_out.set_misc(misc);\n"
     "        Some(msg_out)\n"
     "    }\n\n"
     "    fn dosbil_token(&self) -> Option<Vec<u8>> {\n"
     "        self.dosbil_token\n"
     "            .as_ref()\n"
     "            .filter(|(_, at)| at.elapsed() < DOSBIL_TOKEN_VALID)\n"
     "            .map(|(t, _)| t.as_bytes().to_vec())\n"
     "    }\n\n"
     "    pub fn mark_restarting_remote_device(&mut self) {\n"),
    # Anahtar gecmezse normal parola sorma akisina don
    ("    } else if err == LOGIN_MSG_PASSWORD_WRONG {\n        lc.write().unwrap().password = Default::default();\n",
     "    } else if err == LOGIN_MSG_PASSWORD_WRONG {\n        lc.write().unwrap().dosbil_token = None;\n        lc.write().unwrap().password = Default::default();\n"),
    ("    lc.write().unwrap().password = password.clone();\n\n    let request_approval = lc.read().unwrap().skips_saved_password();\n",
     "    lc.write().unwrap().password = password.clone();\n\n"
     "    let mut request_approval = lc.read().unwrap().skips_saved_password();\n"
     "    // Anahtar kayitli parolanin yerine yazilmaz, yalniz bu giriste kullanilir\n"
     "    let dosbil_token = lc.read().unwrap().dosbil_token();\n"
     "    if let Some(token) = dosbil_token {\n"
     "        password = token;\n"
     "        request_approval = false;\n"
     "    }\n"),
])
degistir("src/ui_session_interface.rs", [
    ("        lc.mark_restarting_remote_device();\n        let msg = lc.restart_remote_device();\n",
     "        lc.mark_restarting_remote_device();\n"
     "        if let Some(token) = lc.dosbil_new_token_msg() {\n"
     "            self.send(Data::Message(token));\n"
     "        }\n"
     "        let msg = lc.restart_remote_device();\n"),
])

# --- Baglanilan taraf
degistir("src/server/connection.rs", [
    ("        #[cfg(target_os = \"windows\")]\n        {\n            platform_additions.insert(\n                \"is_installed\".into(),\n",
     "        #[cfg(target_os = \"windows\")]\n        {\n"
     "            if self.restart && dosbil_token_store::supported() {\n"
     "                platform_additions.insert(\"dosbil_restart_token\".into(), json!(true));\n"
     "            }\n"
     "            platform_additions.insert(\n                \"is_installed\".into(),\n"),
    ("                    Some(misc::Union::RestartRemoteDevice(_)) => {\n",
     "                    #[cfg(target_os = \"windows\")]\n"
     "                    Some(misc::Union::DosbilRestartToken(token)) => {\n"
     "                        if self.restart && dosbil_token_store::supported() {\n"
     "                            dosbil_token_store::save(&self.lr.my_id, &token);\n"
     "                        }\n"
     "                    }\n"
     "                    Some(misc::Union::RestartRemoteDevice(_)) => {\n"),
    ("    fn validate_password(&mut self, allow_permanent_password: bool) -> bool {\n",
     "    fn validate_password(&mut self, allow_permanent_password: bool) -> bool {\n"
     "        #[cfg(target_os = \"windows\")]\n"
     "        if let Some(token) = dosbil_token_store::load(&self.lr.my_id) {\n"
     "            if self.verify_h1(token.as_bytes()) {\n"
     "                log::info!(\"Yeniden baslatma sonrasi geri baglanti\");\n"
     "                self.set_conn_audit_primary_auth(ConnAuditPrimaryAuth::TemporaryPassword);\n"
     "                return true;\n"
     "            }\n"
     "        }\n"),
    ("#[cfg(windows)]\nuse crate::virtual_display_manager;\n",
     r'''#[cfg(windows)]
use crate::virtual_display_manager;

/// Yeniden baslatma sonrasi parolasiz geri baglanma anahtari.
/// Dosya yalniz SYSTEM olarak calisan kurulu programda, servisin kendi klasorunde durur.
#[cfg(target_os = "windows")]
mod dosbil_token_store {
    use hbb_common::{config::Config, get_time, log};
    const VALID_MS: i64 = 30 * 60 * 1000;

    pub fn supported() -> bool {
        crate::platform::is_installed() && crate::platform::is_root()
    }

    fn file() -> std::path::PathBuf {
        Config::path("dosbil_geri_baglan")
    }

    pub fn encode(id: &str, token: &str, now: i64) -> Option<String> {
        let ok = token.len() == 64 && token.bytes().all(|b| b.is_ascii_hexdigit());
        if !ok || id.is_empty() || id.contains('\n') {
            return None;
        }
        Some(format!("{}\n{}\n{}", now + VALID_MS, token, id))
    }

    /// Err: dosya gecersiz ya da suresi dolmus, silinmeli
    pub fn decode(s: &str, id: &str, now: i64) -> Result<Option<String>, ()> {
        let mut it = s.splitn(3, '\n');
        let until: i64 = it.next().and_then(|x| x.parse().ok()).ok_or(())?;
        let token = it.next().ok_or(())?;
        let owner = it.next().ok_or(())?;
        if now >= until || until - now > VALID_MS || token.len() != 64 {
            return Err(());
        }
        Ok((owner == id).then(|| token.to_owned()))
    }

    pub fn save(id: &str, token: &str) {
        if let Some(s) = encode(id, token, get_time()) {
            if let Err(e) = std::fs::write(file(), s) {
                log::error!("Geri baglanma anahtari yazilamadi: {}", e);
            }
        }
    }

    pub fn load(id: &str) -> Option<String> {
        if !supported() {
            return None;
        }
        let s = std::fs::read_to_string(file()).ok()?;
        match decode(&s, id, get_time()) {
            Ok(t) => t,
            Err(_) => {
                std::fs::remove_file(file()).ok();
                None
            }
        }
    }
}
'''),
])
