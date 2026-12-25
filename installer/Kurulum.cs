// Dosbil Uzaktan Destek - sessiz kurulum
// Cift tiklayinca: soru sormadan kurar, masaustune kisayol koyar, programi acar.
// Derleme (Windows, .NET Framework 4 csc): workflow icinde yapilir.
using System;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Threading;
using System.Windows.Forms;

[assembly: AssemblyTitle("Dosbil Uzaktan Destek Kurulum")]
[assembly: AssemblyProduct("Dosbil Uzaktan Destek")]
[assembly: AssemblyCompany("Dosbil Bilgisayar")]
[assembly: AssemblyCopyright("Hazirlayan: Onsel Ozden")]

static class Kurulum
{
    // Workflow derlerken bu degerleri /define yerine sabit olarak kullaniyoruz.
    const string AppName = "Dosbil";                       // Program Files\Dosbil\Dosbil.exe
    const string ShortcutName = "Dosbil Uzaktan Destek";   // masaustu kisayol adi
    const string ResourceName = "client.exe";

    [STAThread]
    static int Main()
    {
        try
        {
            string tempDir = Path.Combine(Path.GetTempPath(), "DosbilKurulum");
            Directory.CreateDirectory(tempDir);
            string clientExe = Path.Combine(tempDir, "Dosbil_Uzaktan_Destek.exe");

            using (Stream s = Assembly.GetExecutingAssembly().GetManifestResourceStream(ResourceName))
            using (FileStream f = File.Create(clientExe))
            {
                s.CopyTo(f);
            }

            string pf = Environment.GetFolderPath(Environment.SpecialFolder.ProgramFiles);

            ProcessStartInfo psi = new ProcessStartInfo(clientExe, "--silent-install");
            psi.UseShellExecute = false;
            psi.CreateNoWindow = true;
            psi.WorkingDirectory = tempDir;
            Process packer = Process.Start(psi);

            // Kurulumun bitmesini bekle (en fazla 3 dk):
            // paketleyici kapanmis, Program Files disindan calisan Dosbil islemi kalmamis,
            // kurulu exe bulunmus olmali; 3 kez ust uste saglanirsa bitmis say.
            Thread.Sleep(3000);
            string target = null;
            int ok = 0;
            for (int i = 0; i < 180 && ok < 3; i++)
            {
                target = FindInstalledExe(pf);
                bool busy = !packer.HasExited || InstallerStillRunning(pf);
                if (!busy && target != null) ok++; else ok = 0;
                Thread.Sleep(1000);
            }

            if (target == null || !File.Exists(target))
            {
                MessageBox.Show("Kurulum tamamlanamadi.", "Dosbil Uzaktan Destek",
                    MessageBoxButtons.OK, MessageBoxIcon.Error);
                return 1;
            }

            EnsureDesktopShortcut(target);

            // Programi yonetici olarak degil, normal kullanici olarak ac.
            Process.Start("explorer.exe", "\"" + target + "\"");

            try { File.Delete(clientExe); } catch { }
            return 0;
        }
        catch (Exception ex)
        {
            MessageBox.Show("Kurulum hatasi:\n" + ex.Message, "Dosbil Uzaktan Destek",
                MessageBoxButtons.OK, MessageBoxIcon.Error);
            return 2;
        }
    }

    // Program Files altinda adi "Dosbil" ile baslayan klasordeki ayni adli exe
    // (64 bit: Dosbil\Dosbil.exe; 32 bit surumun adi farkli olabilir).
    static string FindInstalledExe(string pf)
    {
        string preferred = Path.Combine(Path.Combine(pf, AppName), AppName + ".exe");
        if (File.Exists(preferred)) return preferred;
        try
        {
            foreach (string dir in Directory.GetDirectories(pf, AppName + "*"))
            {
                string exe = Path.Combine(dir, Path.GetFileName(dir) + ".exe");
                if (File.Exists(exe)) return exe;
            }
        }
        catch { }
        return null;
    }

    static bool InstallerStillRunning(string pf)
    {
        int self = Process.GetCurrentProcess().Id;
        foreach (Process p in Process.GetProcesses())
        {
            try
            {
                if (p.Id == self) continue;
                if (p.ProcessName.IndexOf(AppName, StringComparison.OrdinalIgnoreCase) < 0) continue;
                string path = p.MainModule.FileName;
                if (!path.StartsWith(pf, StringComparison.OrdinalIgnoreCase))
                    return true;
            }
            catch { }
        }
        return false;
    }

    static void EnsureDesktopShortcut(string target)
    {
        string publicDesktop = Environment.GetFolderPath(Environment.SpecialFolder.CommonDesktopDirectory);
        string userDesktop = Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory);
        foreach (string d in new[] { publicDesktop, userDesktop })
        {
            try { if (Directory.GetFiles(d, AppName + "*.lnk").Length > 0) return; } catch { }
        }

        try
        {
            Type t = Type.GetTypeFromProgID("WScript.Shell");
            object shell = Activator.CreateInstance(t);
            object lnk = t.InvokeMember("CreateShortcut", BindingFlags.InvokeMethod, null, shell,
                new object[] { Path.Combine(publicDesktop, ShortcutName + ".lnk") });
            Type lt = lnk.GetType();
            lt.InvokeMember("TargetPath", BindingFlags.SetProperty, null, lnk, new object[] { target });
            lt.InvokeMember("WorkingDirectory", BindingFlags.SetProperty, null, lnk,
                new object[] { Path.GetDirectoryName(target) });
            lt.InvokeMember("IconLocation", BindingFlags.SetProperty, null, lnk, new object[] { target + ",0" });
            lt.InvokeMember("Save", BindingFlags.InvokeMethod, null, lnk, null);
        }
        catch { }
    }
}
