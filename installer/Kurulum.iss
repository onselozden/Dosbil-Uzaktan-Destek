; Dosbil Uzaktan Destek - soru sormadan kurulum (Inno Setup)
; Derleme: iscc /DSurum=1.5.5.1 /DKaynak=<program klasoru> /DIkon=<ico> /DCikti=<klasor> /DDosyaAdi=DosbilDestek-Kurulum Kurulum.iss
#define Uygulama "Dosbil"
#define Ad "Dosbil Uzaktan Destek"

[Setup]
AppId=DosbilUzaktanDestekKurulum
AppName={#Ad}
AppVersion={#Surum}
AppVerName={#Ad} {#Surum}
AppPublisher=Dosbil Bilgisayar
AppPublisherURL=https://dosbil.com.tr
VersionInfoVersion={#Surum}
VersionInfoCompany=Dosbil Bilgisayar
VersionInfoProductName={#Ad}
VersionInfoDescription={#Ad} Kurulum
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=admin
; Kaldirma kaydini programin kendisi olusturur
CreateAppDir=no
Uninstallable=no
; Sayfa yok: cift tiklayinca yalniz ilerleme cubugu gorunur
DisableWelcomePage=yes
DisableReadyPage=yes
DisableFinishedPage=yes
DisableProgramGroupPage=yes
CloseApplications=no
WizardStyle=modern
SetupIconFile={#Ikon}
Compression=lzma2/max
SolidCompression=yes
OutputDir={#Cikti}
OutputBaseFilename={#DosyaAdi}

[Languages]
Name: "tr"; MessagesFile: "compiler:Languages\Turkish.isl"

[Files]
Source: "{#Kaynak}\*"; DestDir: "{tmp}\dosbil"; Flags: recursesubdirs createallsubdirs ignoreversion deleteafterinstall

[Code]
function KisayolVar(Klasor: String): Boolean;
var
  R: TFindRec;
begin
  Result := FindFirst(Klasor + '\{#Uygulama}*.lnk', R);
  if Result then FindClose(R);
end;

procedure CurPageChanged(CurPageID: Integer);
begin
  // Inno en az bir sayfa gosterir; "Kur" dugmesine kendimiz basiyoruz
  if CurPageID = wpReady then PostMessage(WizardForm.NextButton.Handle, $00F5, 0, 0);
end;

function Calistir(Dosya, Param: String): Integer;
begin
  if not Exec(ExpandConstant(Dosya), Param, '', SW_HIDE, ewWaitUntilTerminated, Result) then Result := -1;
  Log(Dosya + ' ' + Param + ' -> ' + IntToStr(Result));
end;

// Eski Dosbil'i kapatir ve exe'nin kilidinin kalktigindan emin olur.
// Kilitli kalirsa yeni exe ustune yazilamiyor, kurulum yarim kaliyordu.
procedure EskiyiKapat(Hedef: String);
var
  I: Integer;
begin
  Calistir('{sys}\sc.exe', 'stop {#Uygulama}');
  for I := 1 to 30 do
  begin
    Calistir('{sys}\taskkill.exe', '/F /IM {#Uygulama}.exe');
    if not FileExists(Hedef) then Exit;
    DeleteFile(Hedef + '.eski');
    if RenameFile(Hedef, Hedef + '.eski') then
    begin
      Log('Eski exe serbest, deneme ' + IntToStr(I));
      Exit;
    end;
    Log('Eski exe kilitli, deneme ' + IntToStr(I));
    Sleep(1000);
  end;
end;

function Ayni(A, B: String): Boolean;
begin
  Result := False;
  if not (FileExists(A) and FileExists(B)) then Exit;
  try
    Result := GetSHA256OfFile(A) = GetSHA256OfFile(B);
  except
    Log('Karsilastirilamadi: ' + B);
  end;
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  Kod, Tur: Integer;
  Kaynak, Klasor, Hedef: String;
  Tamam: Boolean;
begin
  if CurStep <> ssPostInstall then Exit;
  Kaynak := ExpandConstant('{tmp}\dosbil');
  Klasor := ExpandConstant('{commonpf64}\{#Uygulama}');
  Hedef := Klasor + '\{#Uygulama}.exe';
  WizardForm.StatusLabel.Caption := '{#Ad} kuruluyor...';
  Tamam := False;
  for Tur := 1 to 2 do
  begin
    EskiyiKapat(Hedef);
    if not Exec(Kaynak + '\{#Uygulama}.exe', '--silent-install', Kaynak, SW_HIDE, ewWaitUntilTerminated, Kod) then
      Log('Kurulum baslatilamadi: ' + SysErrorMessage(Kod));
    // Yalniz "dosya var mi" degil, gercekten yeni surum mu diye bakilir
    Tamam := Ayni(Kaynak + '\{#Uygulama}.exe', Hedef) and Ayni(Kaynak + '\librustdesk.dll', Klasor + '\librustdesk.dll');
    Log('Tur ' + IntToStr(Tur) + ' yeni surum yerinde: ' + IntToStr(Ord(Tamam)));
    if Tamam and (Calistir('{sys}\sc.exe', 'query {#Uygulama}') = 0) then Break;
  end;
  if not FileExists(Hedef) then RenameFile(Hedef + '.eski', Hedef);
  DeleteFile(Hedef + '.eski');
  if not Tamam then
  begin
    SuppressibleMsgBox('Kurulum tamamlanamadı. Bilgisayarı yeniden başlatıp kurulumu tekrar çalıştırın.', mbError, MB_OK, IDOK);
    Exit;
  end;
  if not (KisayolVar(ExpandConstant('{commondesktop}')) or KisayolVar(ExpandConstant('{userdesktop}'))) then
    CreateShellLink(ExpandConstant('{commondesktop}\{#Ad}.lnk'), '', Hedef, '', Klasor, Hedef, 0, SW_SHOWNORMAL);
  if not WizardSilent then
    ExecAsOriginalUser(Hedef, '', '', SW_SHOWNORMAL, ewNoWait, Kod);
end;
