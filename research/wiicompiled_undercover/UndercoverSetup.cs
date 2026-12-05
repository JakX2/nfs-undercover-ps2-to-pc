// Standalone GUI bootstrap; embeds the authored PowerShell setup script.
using System;
using System.Diagnostics;
using System.IO;
using System.Reflection;
using System.Windows.Forms;

internal static class Setup
{
    [STAThread]
    private static int Main()
    {
        string directory = null;
        try
        {
            if (!Environment.Is64BitOperatingSystem)
                throw new InvalidOperationException("64-bit Windows is required.");
            directory = Path.Combine(Path.GetTempPath(), "UC-setup-" + Guid.NewGuid().ToString("N"));
            Directory.CreateDirectory(directory);
            string script = Path.Combine(directory, "undercover_setup_gui.ps1");
            using (Stream input = Assembly.GetExecutingAssembly().GetManifestResourceStream("UndercoverSetup.ps1"))
            {
                if (input == null) throw new InvalidOperationException("Embedded setup script missing.");
                using (FileStream output = new FileStream(script, FileMode.CreateNew, FileAccess.Write))
                    input.CopyTo(output);
            }
            string system = Environment.GetFolderPath(Environment.SpecialFolder.System);
            var info = new ProcessStartInfo(Path.Combine(system, @"WindowsPowerShell\v1.0\powershell.exe"));
            info.Arguments = "-NoProfile -STA -ExecutionPolicy Bypass -File \"" + script + "\"";
            info.UseShellExecute = false;
            info.CreateNoWindow = true;
            using (Process child = Process.Start(info))
            {
                child.WaitForExit();
                return child.ExitCode;
            }
        }
        catch (Exception e)
        {
            MessageBox.Show(e.Message, "Undercover PC Setup", MessageBoxButtons.OK, MessageBoxIcon.Error);
            return 1;
        }
        finally
        {
            if (directory != null)
            {
                try { Directory.Delete(directory, true); } catch (IOException) { } catch (UnauthorizedAccessException) { }
            }
        }
    }
}
