"""
[TV3] Script tự động điều khiển màn hình desktop và quay clip 1920x1080 (ffmpeg gdigrab)
cho Video Demo Thực Nghiệm (6 phân cảnh) trên đúng commit nộp bài.

Lưu ý trước khi chạy:
  1. Mở khóa màn hình desktop Windows (KHÔNG khóa Win+L trong lúc đang quay).
  2. Không chạm chuột / bàn phím trong suốt ~13 phút chạy tự động.
  3. Toàn bộ đầu ra tạm & video xuất nằm ngoài repo (mặc định ../demo_build/) để git status luôn sạch.

Cách chạy:
  python scripts/auto_record_demo.py --out-dir ../demo_build
Sau đó ghép AI Voice + phụ đề + tua nhanh:
  python scripts/build_demo_video.py --video ../demo_build/demo_raw.mp4 --meta ../demo_build/demo_raw_meta.json --out ../demo_build/demo_final.mp4
"""

import argparse
import ctypes
import json
import os
import shutil
import subprocess
import time
from pathlib import Path

import imageio_ffmpeg


ES_CONTINUOUS = 0x80000000
ES_SYSTEM_REQUIRED = 0x00000001
ES_DISPLAY_REQUIRED = 0x00000002


def prevent_sleep(enable: bool) -> None:
    flags = (ES_CONTINUOUS | ES_SYSTEM_REQUIRED | ES_DISPLAY_REQUIRED) if enable else ES_CONTINUOUS
    ctypes.windll.kernel32.SetThreadExecutionState(flags)


def find_vs_vcvars64() -> str | None:
    for candidate in (
        r"C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat",
        r"C:\Program Files\Microsoft Visual Studio\2022\Enterprise\VC\Auxiliary\Build\vcvars64.bat",
        r"C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvars64.bat",
    ):
        if Path(candidate).exists():
            return candidate
    return None


def find_vs_msbuild() -> str | None:
    for candidate in (
        r"C:\Program Files\Microsoft Visual Studio\2022\Community\MSBuild\Current\Bin\MSBuild.exe",
        r"C:\Program Files\Microsoft Visual Studio\2022\Enterprise\MSBuild\Current\Bin\MSBuild.exe",
        r"C:\Program Files\Microsoft Visual Studio\18\Community\MSBuild\Current\Bin\MSBuild.exe",
    ):
        if Path(candidate).exists():
            return candidate
    return shutil.which("msbuild")


def create_driver_script(
    repo_root: Path,
    out_dir: Path,
    meta_path: Path,
    done_flag: Path,
) -> Path:
    """Sinh script PowerShell phóng to cửa sổ để thực thi tuần tự 6 phân cảnh rõ ràng trên màn hình."""
    repro_data = out_dir / "repro_data"
    repro_res = out_dir / "repro_results"
    repro_charts = out_dir / "repro_charts"
    # Dùng đường dẫn tương đối thuần ASCII cho TSP_Project.exe (tránh lỗi Windows ACP biến dấu tiếng Việt thành '?')
    rel_repro_res = os.path.relpath(repro_res, repo_root)
    edge_prof_1 = out_dir / "_edge_p1"
    edge_prof_2 = out_dir / "_edge_p2"
    ps_log = out_dir / "scenes_ps.log"
    vcvars64 = find_vs_vcvars64()
    msbuild = find_vs_msbuild() or "msbuild"
    build_cmd = (
        f'cmd /c "`"{vcvars64}`" >nul && msbuild TSP_Project.sln /p:Configuration=Release /p:Platform=x64 /m /nologo /v:minimal"'
        if vcvars64
        else f'& "{msbuild}" TSP_Project.sln /p:Configuration=Release /p:Platform=x64 /m /nologo /v:minimal'
    )

    ps_script = out_dir / "_run_demo_scenes.ps1"
    content = rf'''$ErrorActionPreference = "Continue"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8
chcp 65001 >$null
$Host.UI.RawUI.WindowTitle = "TSP Demo Thuc Nghiem - COSC23040"
$Host.UI.RawUI.BackgroundColor = "Black"
$Host.UI.RawUI.ForegroundColor = "White"
Clear-Host

# Phóng to cửa sổ PowerShell 1920x1080 và đặt font chữ to rõ 24px
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public class WinDemo {{
    [DllImport("kernel32.dll")] public static extern IntPtr GetConsoleWindow();
    [DllImport("kernel32.dll")] public static extern IntPtr GetStdHandle(int nStdHandle);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
    [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
    public struct CONSOLE_FONT_INFOEX {{
        public uint cbSize;
        public uint nFont;
        public short dwFontSizeX;
        public short dwFontSizeY;
        public uint FontFamily;
        public uint FontWeight;
        [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 32)]
        public string FaceName;
    }}
    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    public static extern bool SetCurrentConsoleFontEx(IntPtr hConsoleOutput, bool bMaximumWindow, ref CONSOLE_FONT_INFOEX lpConsoleCurrentFontEx);
    public static void Setup() {{
        IntPtr hOut = GetStdHandle(-11);
        CONSOLE_FONT_INFOEX info = new CONSOLE_FONT_INFOEX();
        info.cbSize = (uint)Marshal.SizeOf(typeof(CONSOLE_FONT_INFOEX));
        info.dwFontSizeX = 0;
        info.dwFontSizeY = 24;
        info.FontFamily = 54;
        info.FontWeight = 700;
        info.FaceName = "Consolas";
        SetCurrentConsoleFontEx(hOut, false, ref info);
        ShowWindow(GetConsoleWindow(), 3);
    }}
    public static void Focus() {{
        IntPtr h = GetConsoleWindow();
        ShowWindow(h, 9);
        ShowWindow(h, 3);
        SetForegroundWindow(h);
    }}
}}
"@
[WinDemo]::Setup()
try {{ Start-Transcript -Path "{str(ps_log)}" -Force | Out-Null }} catch {{}}

$repo = "{str(repo_root)}"
Set-Location $repo
$t0 = [System.Diagnostics.Stopwatch]::StartNew()
$meta = @{{ scene_starts = @{{}}; fast_forwards = @() }}

function Mark-Scene($id, $title) {{
    $meta.scene_starts[$id] = [math]::Round($t0.Elapsed.TotalSeconds, 2)
    Write-Host ""
    Write-Host "========================================================================" -ForegroundColor Cyan
    Write-Host "  $title" -ForegroundColor Yellow
    Write-Host "========================================================================" -ForegroundColor Cyan
}}

# --- CANH 1: Gioi thieu & Ma commit ---
Mark-Scene "scene_1_intro" "[CANH 1] GIOI THIEU BAI TOAN TSP & MA COMMIT NOP BAI"
Write-Host ">> git log -1 --oneline" -ForegroundColor Green
git --no-pager log -1 --oneline
Write-Host ">> git status -s" -ForegroundColor Green
git --no-pager status -s
Write-Host ""
Write-Host "Bai toan TSP (NP-kho): 6 giai thuat C++17 (3 Chinh xac + 3 Gan dung)" -ForegroundColor White
Write-Host " - Chinh xac: Vet can O(n!), Held-Karp O(n^2*2^n), Nhanh can (Branch & Bound)"
Write-Host " - Gan dung : Nearest Neighbor O(n^2), 2-opt Best Improvement, MST 2-Approx"
Start-Sleep -Seconds 32

# --- CANH 2: Moi truong & Cai dat ---
Mark-Scene "scene_2_env" "[CANH 2] MOI TRUONG THUC NGHIEM & BIEN DICH THEO README"
Write-Host ">> Cau hinh may & Cong cu:" -ForegroundColor Green
Write-Host " - CPU: 12th Gen Intel(R) Core(TM) i5-12450HX (12 luong)"
Write-Host " - RAM: 12 GB | OS: Windows 11 (64-bit)"
python --version
Write-Host ">> Trich README.md:" -ForegroundColor Green
Get-Content README.md -TotalCount 28
Write-Host ">> Bien dich TSP_Project.sln (Release | x64):" -ForegroundColor Green
{build_cmd}
Start-Sleep -Seconds 14

# --- CANH 3: Chay thuc nghiem chinh ---
Mark-Scene "scene_3_exp" "[CANH 3] CHAY THUC NGHIEM TAI LAP (SINH DU LIEU -> TEST -> BENCHMARK -> VE DO THI)"
if (Test-Path "{str(repro_data)}") {{ Remove-Item "{str(repro_data)}" -Recurse -Force }}
if (Test-Path "{str(repro_res)}") {{ Remove-Item "{str(repro_res)}" -Recurse -Force }}
if (Test-Path "{str(repro_charts)}") {{ Remove-Item "{str(repro_charts)}" -Recurse -Force }}

Write-Host ">> 1) python .\scripts\generate_data.py --output-dir ..\demo_build\repro_data" -ForegroundColor Green
python .\scripts\generate_data.py --output-dir "{str(repro_data)}"
Start-Sleep -Seconds 5

Write-Host ">> 2) .\x64\Release\TSP_Project.exe --test" -ForegroundColor Green
.\x64\Release\TSP_Project.exe --test
Start-Sleep -Seconds 8

Write-Host ">> 3) .\x64\Release\TSP_Project.exe --benchmark --output-dir {rel_repro_res}" -ForegroundColor Green
$bStart = $t0.Elapsed.TotalSeconds
.\x64\Release\TSP_Project.exe --benchmark --output-dir "{rel_repro_res}"
$bEnd = $t0.Elapsed.TotalSeconds
if (($bEnd - $bStart) -gt 45.0) {{
    $meta.fast_forwards += @{{ start = [math]::Round($bStart + 12.0, 2); end = [math]::Round($bEnd - 6.0, 2); speed = 5.0 }}
}}
Start-Sleep -Seconds 6

Write-Host ">> 4) python .\scripts\plot_charts.py --summary ..\demo_build\repro_results\summary.csv --charts-dir ..\demo_build\repro_charts" -ForegroundColor Green
python .\scripts\plot_charts.py --summary "{str(repro_res)}\summary.csv" --charts-dir "{str(repro_charts)}"
Get-ChildItem "{str(repro_charts)}\*.png" | Select-Object Name, Length
Start-Sleep -Seconds 8

# --- CANH 4: Ket qua trong bao cao ---
Mark-Scene "scene_4_results" "[CANH 4] DOI CHIEU BANG SO LIEU & BIEU DO TRONG BAO CAO"
Write-Host ">> Trich ket qua random_euclid (n=11, 20, 500) trong summary.csv:" -ForegroundColor Green
$env:TSP_SUMMARY = "{str(repro_res)}\summary.csv"
python -c "import os, pandas as pd; df=pd.read_csv(os.environ['TSP_SUMMARY']); print(df[(df.dataset_type=='random_euclid') & (df.n.isin([11,20,500]))][['n','algorithm','time_ms_mean','cost_mean','gap_mean_pct']].to_string(index=False))"
Start-Sleep -Seconds 6
$edgeP1a = Start-Process "msedge.exe" -ArgumentList "--user-data-dir=`"{str(edge_prof_1)}_a`"", "--no-first-run", "--no-default-browser-check", "--start-maximized", "`"{str(repro_charts)}\07_all_algorithms_compare_log.png`"" -PassThru
Start-Sleep -Seconds 10
if ($edgeP1a -and -not $edgeP1a.HasExited) {{ $null = $edgeP1a.CloseMainWindow(); Start-Sleep -Milliseconds 600; if (-not $edgeP1a.HasExited) {{ Stop-Process -Id $edgeP1a.Id -Force -ErrorAction SilentlyContinue }} }}
$edgeP1b = Start-Process "msedge.exe" -ArgumentList "--user-data-dir=`"{str(edge_prof_1)}_b`"", "--no-first-run", "--no-default-browser-check", "--start-maximized", "`"{str(repo_root)}\report\BAO_CAO_TIEU_LUAN_TSP.pdf`"" -PassThru
Start-Sleep -Seconds 16
if ($edgeP1b -and -not $edgeP1b.HasExited) {{ $null = $edgeP1b.CloseMainWindow(); Start-Sleep -Milliseconds 600; if (-not $edgeP1b.HasExited) {{ Stop-Process -Id $edgeP1b.Id -Force -ErrorAction SilentlyContinue }} }}
[WinDemo]::Focus()
Start-Sleep -Seconds 4

# --- CANH 5: Mo rong & Diem thuong ---
Mark-Scene "scene_5_bonus" "[CANH 5] PHAN MO RONG: MST 2-APPROX, NON-METRIC/WORST-CASE & 3 BAI LUYEN TAP"
$env:TSP_SUMMARY = "{str(repro_res)}\summary.csv"
python -c "import os, pandas as pd; df=pd.read_csv(os.environ['TSP_SUMMARY']); print(df[df.dataset_type.isin(['wc_bnb','wc_nn','non_metric']) & df.n.isin([10,14,18])][['dataset_type','n','algorithm','time_ms_mean','gap_mean_pct']].to_string(index=False))"
Write-Host ">> Thu muc bai luyen tap practice/:" -ForegroundColor Green
Get-ChildItem practice\ | Select-Object Name, Length
Start-Sleep -Seconds 6
$edgeP2a = Start-Process "msedge.exe" -ArgumentList "--user-data-dir=`"{str(edge_prof_2)}_a`"", "--no-first-run", "--no-default-browser-check", "--start-maximized", "`"{str(repro_charts)}\14_non_metric_and_wc_nn.png`"" -PassThru
Start-Sleep -Seconds 10
if ($edgeP2a -and -not $edgeP2a.HasExited) {{ $null = $edgeP2a.CloseMainWindow(); Start-Sleep -Milliseconds 600; if (-not $edgeP2a.HasExited) {{ Stop-Process -Id $edgeP2a.Id -Force -ErrorAction SilentlyContinue }} }}
$edgeP2b = Start-Process "msedge.exe" -ArgumentList "--user-data-dir=`"{str(edge_prof_2)}_b`"", "--no-first-run", "--no-default-browser-check", "--start-maximized", "`"{str(repo_root)}\report\images\CSES_1690.png`"" -PassThru
Start-Sleep -Seconds 8
if ($edgeP2b -and -not $edgeP2b.HasExited) {{ $null = $edgeP2b.CloseMainWindow(); Start-Sleep -Milliseconds 600; if (-not $edgeP2b.HasExited) {{ Stop-Process -Id $edgeP2b.Id -Force -ErrorAction SilentlyContinue }} }}
$edgeP2c = Start-Process "msedge.exe" -ArgumentList "--user-data-dir=`"{str(edge_prof_2)}_c`"", "--no-first-run", "--no-default-browser-check", "--start-maximized", "`"{str(repo_root)}\report\images\LeetCode_943.png`"" -PassThru
Start-Sleep -Seconds 8
if ($edgeP2c -and -not $edgeP2c.HasExited) {{ $null = $edgeP2c.CloseMainWindow(); Start-Sleep -Milliseconds 600; if (-not $edgeP2c.HasExited) {{ Stop-Process -Id $edgeP2c.Id -Force -ErrorAction SilentlyContinue }} }}
[WinDemo]::Focus()
Start-Sleep -Seconds 4

# --- CANH 6: Ket thuc & Goi nop ---
Mark-Scene "scene_6_outro" "[CANH 6] TONG KET HO SO NOP BAI & KET THUC"
Get-ChildItem . | Select-Object Name, Mode
git --no-pager log -1 --oneline
Start-Sleep -Seconds 10

try {{ Stop-Transcript | Out-Null }} catch {{}}
$meta | ConvertTo-Json -Depth 5 | Set-Content -Path "{str(meta_path)}" -Encoding UTF8
"DONE" | Set-Content -Path "{str(done_flag)}" -Encoding UTF8
'''
    ps_script.write_text(content, encoding="utf-8-sig")
    return ps_script


def record_desktop(repo_root: Path, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    raw_mp4 = out_dir / "demo_raw.mp4"
    meta_json = out_dir / "demo_raw_meta.json"
    done_flag = out_dir / "_done.flag"
    if done_flag.exists():
        done_flag.unlink()

    ps_script = create_driver_script(repo_root, out_dir, meta_json, done_flag)
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

    ffmpeg_log = out_dir / "ffmpeg_record.log"
    prevent_sleep(True)
    ff_proc = None
    log_fh = open(ffmpeg_log, "w", encoding="utf-8", errors="replace")
    try:
        # Ghi toàn màn hình 1920x1080 ở 30fps bằng gdigrab (probesize 50M để nhận khung BMP 8.3MB/frame)
        ff_cmd = [
            ffmpeg_exe,
            "-y",
            "-hide_banner",
            "-probesize",
            "50M",
            "-analyzeduration",
            "10M",
            "-f",
            "gdigrab",
            "-framerate",
            "30",
            "-video_size",
            "1920x1080",
            "-i",
            "desktop",
            "-c:v",
            "libx264",
            "-preset",
            "ultrafast",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            str(raw_mp4),
        ]
        ff_proc = subprocess.Popen(
            ff_cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=log_fh,
        )
        time.sleep(2.5)
        if ff_proc.poll() is not None:
            log_fh.flush()
            tail = ffmpeg_log.read_text(encoding="utf-8", errors="replace")[-1000:]
            raise RuntimeError(f"ffmpeg gdigrab thoat som (rc={ff_proc.returncode}):\n{tail}")

        si = subprocess.STARTUPINFO()
        si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        si.wShowWindow = 3  # SW_SHOWMAXIMIZED
        ps_proc = subprocess.Popen(
            ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps_script)],
            creationflags=subprocess.CREATE_NEW_CONSOLE,
            startupinfo=si,
        )
        ps_proc.wait()
        time.sleep(1.5)
    finally:
        if ff_proc and ff_proc.poll() is None:
            try:
                ff_proc.communicate(input=b"q", timeout=20)
            except Exception:
                ff_proc.terminate()
        log_fh.close()
        prevent_sleep(False)

    if not raw_mp4.exists() or raw_mp4.stat().st_size < 10240:
        tail = ffmpeg_log.read_text(encoding="utf-8", errors="replace")[-1000:] if ffmpeg_log.exists() else ""
        raise RuntimeError(f"Khong tao duoc video tho hop le: {raw_mp4}\n{tail}")

    print(f"[DONE] Da quay xong video tho: {raw_mp4} ({raw_mp4.stat().st_size} bytes)")
    print(f"[DONE] Da luu moc thoi gian: {meta_json}")


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Tự động quay video demo thực nghiệm TSP 1080p")
    parser.add_argument("--out-dir", type=Path, default=root.parent / "demo_build")
    args = parser.parse_args()
    record_desktop(root, args.out_dir.resolve())


if __name__ == "__main__":
    main()
