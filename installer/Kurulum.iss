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
Source: "pencere\logo-*.bmp"; Flags: dontcopy
Source: "{#Kaynak}\*"; DestDir: "{tmp}\dosbil"; Flags: recursesubdirs createallsubdirs ignoreversion deleteafterinstall

[Code]
function KisayolVar(Klasor: String): Boolean;
var
  R: TFindRec;
begin
  Result := FindFirst(Klasor + '\{#Uygulama}*.lnk', R);
  if Result then FindClose(R);
end;

// --- Kucuk siyah pencere: ustte logo, altta ilerleme cubugu (renkler programin koyu temasi)
const
  RENK_ZEMIN = $2B2524;  // #24252B
  RENK_YOL = $4B423F;    // #3F424B
  RENK_DOLU = $FF7100;   // #0071FF
  RENK_YAZI = $D0C8C4;

var
  Yol, Dolu: TPanel;
  Durum: TNewStaticText;
  Oran, Hedeflenen: Integer;  // binde
  Sayac: LongWord;

function SetTimer(Wnd, Id, Ms, Fn: LongWord): LongWord; external 'SetTimer@user32.dll stdcall';
function KillTimer(Wnd, Id: LongWord): LongWord; external 'KillTimer@user32.dll stdcall';

procedure Ciz;
begin
  Dolu.Width := (Yol.Width * Oran) div 1000;
  Dolu.Update;
end;

procedure Adim(H, Msg, Id, Zaman: LongWord);
begin
  if Oran < Hedeflenen then
  begin
    Oran := Oran + 1 + (Hedeflenen - Oran) div 60;
    Ciz;
  end;
end;

procedure InitializeWizard;
var
  Resim: TBitmapImage;
  Olcek, G: Integer;
  Ad: String;
begin
  Olcek := (ScaleX(1000) * 100) div 1000;
  if Olcek <= 100 then Ad := 'logo-100.bmp'
  else if Olcek <= 125 then Ad := 'logo-125.bmp'
  else if Olcek <= 150 then Ad := 'logo-150.bmp'
  else if Olcek <= 175 then Ad := 'logo-175.bmp'
  else Ad := 'logo-200.bmp';
  ExtractTemporaryFile(Ad);

  WizardForm.OuterNotebook.Hide;
  WizardForm.Bevel.Hide;
  WizardForm.BeveledLabel.Hide;
  WizardForm.BorderStyle := bsNone;
  WizardForm.Constraints.MinWidth := 0;
  WizardForm.Constraints.MinHeight := 0;
  WizardForm.ClientWidth := ScaleX(300);
  WizardForm.ClientHeight := ScaleY(216);
  WizardForm.Position := poScreenCenter;
  WizardForm.Color := RENK_ZEMIN;
  // Dugmeler gorunmez ama calisir
  WizardForm.NextButton.Left := -ScaleX(1000);
  WizardForm.BackButton.Left := -ScaleX(1000);
  WizardForm.CancelButton.Left := -ScaleX(1000);

  G := ScaleX(120);
  Resim := TBitmapImage.Create(WizardForm);
  Resim.Parent := WizardForm;
  Resim.SetBounds((WizardForm.ClientWidth - G) div 2, ScaleY(18), G, G);
  Resim.Stretch := True;
  Resim.Bitmap.LoadFromFile(ExpandConstant('{tmp}\') + Ad);

  Yol := TPanel.Create(WizardForm);
  Yol.Parent := WizardForm;
  Yol.BevelOuter := bvNone;
  Yol.ParentBackground := False;
  Yol.Color := RENK_YOL;
  Yol.SetBounds(ScaleX(32), ScaleY(158), WizardForm.ClientWidth - 2 * ScaleX(32), ScaleY(6));

  Dolu := TPanel.Create(WizardForm);
  Dolu.Parent := Yol;
  Dolu.BevelOuter := bvNone;
  Dolu.ParentBackground := False;
  Dolu.Color := RENK_DOLU;
  Dolu.SetBounds(0, 0, 0, Yol.Height);

  Durum := TNewStaticText.Create(WizardForm);
  Durum.Parent := WizardForm;
  Durum.AutoSize := True;
  Durum.Color := RENK_ZEMIN;
  Durum.Font.Color := RENK_YAZI;
  Durum.Caption := 'Kuruluyor, lütfen bekleyin...';
  Durum.Left := (WizardForm.ClientWidth - Durum.Width) div 2;
  Durum.Top := ScaleY(176);

  Sayac := SetTimer(0, 0, 60, CreateCallback(@Adim));
end;

procedure DeinitializeSetup;
begin
  if Sayac <> 0 then KillTimer(0, Sayac);
end;

procedure CurPageChanged(CurPageID: Integer);
begin
  // Inno en az bir sayfa gosterir; "Kur" dugmesine kendimiz basiyoruz
  if CurPageID = wpReady then PostMessage(WizardForm.NextButton.Handle, $00F5, 0, 0);
end;

// Dosyalar acilirken cubugun ilk yarisi dolar
procedure CurInstallProgressChanged(CurProgress, MaxProgress: Integer);
begin
  if MaxProgress <= 0 then Exit;
  Hedeflenen := (CurProgress div ((MaxProgress div 500) + 1));
  if Oran < Hedeflenen then begin Oran := Hedeflenen; Ciz; end;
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
  Hedeflenen := 950;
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
  Oran := 1000; Ciz;
  if not (KisayolVar(ExpandConstant('{commondesktop}')) or KisayolVar(ExpandConstant('{userdesktop}'))) then
    CreateShellLink(ExpandConstant('{commondesktop}\{#Ad}.lnk'), '', Hedef, '', Klasor, Hedef, 0, SW_SHOWNORMAL);
  if not WizardSilent then
    ExecAsOriginalUser(Hedef, '', '', SW_SHOWNORMAL, ewNoWait, Kod);
end;
