# Dosbil Uzaktan Destek

RustDesk tabanlı, DOSBİL'e özel Windows istemcisi. Bu repo derlemeyi GitHub Actions'ta kendisi yapıyor. rdgen sitesine bağlı değil.

## Derleme

1. **Actions** → **Windows Derle** → **Run workflow**
2. 45–70 dakika sürer
3. Bitince exe ve msi dosyaları **Releases** sayfasında ve çalıştırmanın **Artifacts** bölümünde olur

## Ayarlar

- `config/ayarlar.json`: sunucu, key, uygulama adı, izinler (rdgen'in `site_config.json` dosyasıyla aynı alanlar)
- `assets/icon.png`: program ikonu
- `assets/logo.png`: ana ekrandaki logo
- `assets/privacy.png`: gizlilik modunda karşı tarafta görünen ekran

Android APK için **Android Derle** workflow'u kullanılır (arm64). İmza anahtarı depoda durmaz, depo sırlarından (`ANDROID_KEYSTORE_B64`, `ANDROID_KEYSTORE_PASSWORD`) okunur.

Bu dosyalardan birini değiştir, commit et ve yeniden derle.

RustDesk sürümü `ayarlar.json` içindeki `version` alanından okunur. Çalıştırırken başka bir sürüm de yazabilirsin.

## Sürüm numarası ve Güncelle butonu

Sürüm `RustDesk sürümü.bizim numaramız` biçimindedir (örnek `1.5.5.0`). Son rakam her yayında kendiliğinden artar, RustDesk sürümü değişince 0'dan başlar. Program açılınca Dosbil-Destek-Indir'deki sürüm dosyasına bakar; yayında daha yeni bir derleme varsa **Güncelle** butonu çıkar ve sabit indirme linkini açar.

## Kaynak

Workflow ve yamalar [bryangerlach/rdgen](https://github.com/bryangerlach/rdgen) projesinden alındı (GPL-3.0).

Temel alınan program [RustDesk](https://github.com/rustdesk/rustdesk) (AGPL-3.0). DOSBİL adı ve logosu DOSBİL'in tescilli markasıdır, lisansın kapsamında değildir.
