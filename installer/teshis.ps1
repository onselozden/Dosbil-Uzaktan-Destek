# Dosbil teshis: sadece okur, hicbir seyi degistirmez. Parola/ayar dosyalarinin icini okumaz.
$ErrorActionPreference = 'SilentlyContinue'
$c = 'C:\Program Files\Dosbil'
$r = @()
$r += "ZAMAN $(Get-Date -Format s)  acilis $((Get-CimInstance Win32_OperatingSystem).LastBootUpTime.ToString('s'))"
$r += '--- DOSYALAR'
$r += Get-ChildItem $c -File | Where-Object { $_.Name -match '^(Dosbil|librustdesk|RuntimeBroker)' } | ForEach-Object { "$($_.Name) | $($_.VersionInfo.FileVersion) | $($_.Length) | $($_.LastWriteTime.ToString('s'))" }
$r += '--- SERVIS'
$r += Get-CimInstance Win32_Service -Filter "Name='Dosbil'" | ForEach-Object { "$($_.State) | $($_.StartMode) | pid $($_.ProcessId) | $($_.PathName)" }
$r += '--- ISLEMLER'
$r += Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'Dosbil|RustDesk' } | ForEach-Object { "pid $($_.ProcessId) | oturum $($_.SessionId) | $($_.CreationDate.ToString('s')) | $($_.CommandLine)" }
$r += '--- OTURUMLAR'
$r += (query session) 
$r += '--- PORTLAR'
foreach ($p in 21115, 21116, 21117) { $t = New-Object Net.Sockets.TcpClient; $ok = $t.ConnectAsync('94.54.129.87', $p).Wait(3000) -and $t.Connected; $t.Close(); $r += "$p : $ok" }
$r += '--- DEFENDER'
$r += Get-MpThreatDetection | Sort-Object InitialDetectionTime | Select-Object -Last 3 | ForEach-Object { "$($_.InitialDetectionTime) | $($_.ThreatID) | $($_.Resources -join ' ; ')" }
$r += '--- AYAR DOSYALARI (yalniz ad ve tarih)'
$kok = "$env:APPDATA\Dosbil", 'C:\Windows\ServiceProfiles\LocalService\AppData\Roaming\Dosbil'
$r += $kok | ForEach-Object { Get-ChildItem "$_\config" -File } | ForEach-Object { "$($_.FullName) | $($_.Length) | $($_.LastWriteTime.ToString('s'))" }
$r += '--- KAYITLAR'
foreach ($k in $kok) {
  Get-ChildItem "$k\log" -Recurse -File | Sort-Object LastWriteTime | Select-Object -Last 5 | ForEach-Object {
    $r += "## $($_.FullName) $($_.LastWriteTime.ToString('s'))"
    $r += Get-Content $_.FullName -Tail 18 | Where-Object { $_ -notmatch 'password|secret' } | ForEach-Object { if ($_.Length -gt 260) { $_.Substring(0, 260) } else { $_ } }
  }
}
$r = $r | Out-String -Width 400
$r | Set-Content "$env:PUBLIC\Desktop\dosbil-teshis.txt" -Encoding UTF8
$r | Set-Clipboard
'TAMAM - sonuc panoya kopyalandi, masaustunde dosbil-teshis.txt olarak da duruyor'
