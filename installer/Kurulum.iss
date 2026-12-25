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

procedure CurStepChanged(CurStep: TSetupStep);
var
  Kod, I: Integer;
  Hedef: String;
begin
  if CurStep <> ssPostInstall then Exit;
  Hedef := ExpandConstant('{commonpf64}\{#Uygulama}\{#Uygulama}.exe');
  WizardForm.StatusLabel.Caption := '{#Ad} kuruluyor...';
  if not Exec(ExpandConstant('{tmp}\dosbil\{#Uygulama}.exe'), '--silent-install', ExpandConstant('{tmp}\dosbil'), SW_HIDE, ewWaitUntilTerminated, Kod) then
  begin
    SuppressibleMsgBox('Kurulum baslatilamadi: ' + SysErrorMessage(Kod), mbError, MB_OK, IDOK);
    Exit;
  end;
  I := 0;
  while (not FileExists(Hedef)) and (I < 60) do begin Sleep(1000); I := I + 1; end;
  if not FileExists(Hedef) then
  begin
    SuppressibleMsgBox('Kurulum tamamlanamadi.', mbError, MB_OK, IDOK);
    Exit;
  end;
  if not (KisayolVar(ExpandConstant('{commondesktop}')) or KisayolVar(ExpandConstant('{userdesktop}'))) then
    CreateShellLink(ExpandConstant('{commondesktop}\{#Ad}.lnk'), '', Hedef, '', ExpandConstant('{commonpf64}\{#Uygulama}'), Hedef, 0, SW_SHOWNORMAL);
  if not WizardSilent then
    ExecAsOriginalUser(Hedef, '', '', SW_SHOWNORMAL, ewNoWait, Kod);
end;
